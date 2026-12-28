import marshal
import os
import struct
import sys
from pathlib import Path
from PyInstaller.archive.readers import CArchiveReader, ZlibArchiveReader
from PyInstaller.archive.writers import CArchiveWriter, ZlibArchiveWriter
from PyInstaller.building.utils import get_code_object, replace_filename_in_code_object
from PyInstaller.loader.pyimod01_archive import PYZ_ITEM_NSPKG, PYZ_ITEM_PKG

app_exe = Path(sys.argv[1]).resolve()
source_app = Path(sys.argv[2]).resolve()
source_version = Path(sys.argv[3]).resolve()
output_exe = Path(sys.argv[4]).resolve()
work = Path(sys.argv[5]).resolve()
work.mkdir(parents=True, exist_ok=True)

archive = CArchiveReader(str(app_exe))
old_pyz_bytes = archive.extract("PYZ.pyz")
old_pyz_path = work / "original-pyz.pyz"
old_pyz_path.write_bytes(old_pyz_bytes)
old_pyz = ZlibArchiveReader(str(old_pyz_path))
new_pyz_path = work / "updated-pyz.pyz"

version_code = compile(source_version.read_text(encoding="utf-8-sig"), "IndoSubMod_version.py", "exec")
pyz_entries = []
code_dict = {}
for name, (kind, _offset, _length) in old_pyz.toc.items():
    if kind == PYZ_ITEM_NSPKG:
        pyz_entries.append((name, "-", "PYMODULE"))
        continue
    code = version_code if name == "IndoSubMod_version" else old_pyz.extract(name)
    code_dict[name] = code
    if kind == PYZ_ITEM_PKG:
        source_name = name.replace(".", "/") + "/__init__.py"
    else:
        source_name = name.replace(".", "/") + ".py"
    pyz_entries.append((name, source_name, "PYMODULE"))
ZlibArchiveWriter(str(new_pyz_path), pyz_entries, code_dict)

script_code = get_code_object("IndoSubMod", str(source_app), optimize=0)
script_code = replace_filename_in_code_object(script_code, "IndoSubMod.py")
script_bytes = marshal.dumps(script_code)

new_archive_path = work / "updated-carchive.bin"
writer = object.__new__(CArchiveWriter)
writer._collected_names = set()
toc = []
with open(app_exe, "rb") as original, open(new_archive_path, "wb") as output:
    for name, meta in archive.toc.items():
        offset, stored_length, original_length, compressed, kind = meta
        if kind == "o":
            continue
        if name == "IndoSubMod":
            toc.append(writer._write_blob(output, script_bytes, name, kind, compress=bool(compressed)))
        elif name == "PYZ.pyz":
            toc.append(writer._write_blob(output, new_pyz_path.read_bytes(), name, kind, compress=bool(compressed)))
        else:
            original.seek(archive._start_offset + offset)
            payload = original.read(stored_length)
            if len(payload) != stored_length:
                raise IOError(f"Could not read complete archive entry: {name}")
            new_offset = output.tell()
            output.write(payload)
            toc.append((new_offset, stored_length, original_length, compressed, kind, name))
    for option in archive.options:
        toc.append(writer._write_blob(output, b"", option, "o", compress=False))
    toc_offset = output.tell()
    toc_data = writer._serialize_toc(toc)
    output.write(toc_data)
    archive_length = toc_offset + len(toc_data) + writer._COOKIE_LENGTH
    cookie = struct.pack(
        writer._COOKIE_FORMAT,
        writer._COOKIE_MAGIC_PATTERN,
        archive_length,
        toc_offset,
        len(toc_data),
        sys.version_info[0] * 100 + sys.version_info[1],
        b"python312.dll",
    )
    output.write(cookie)

with open(app_exe, "rb") as original, open(output_exe, "wb") as output:
    prefix = original.read(archive._start_offset)
    output.write(prefix)
    output.write(new_archive_path.read_bytes())

check = CArchiveReader(str(output_exe))
script_blob = check.extract("IndoSubMod")
code = marshal.loads(script_blob)
if not hasattr(code, "co_consts") or "APP_VERSION" not in source_version.read_text(encoding="utf-8-sig"):
    raise RuntimeError("Updated application entry validation failed")
check_pyz_path = work / "check-pyz.pyz"
check_pyz_path.write_bytes(check.extract("PYZ.pyz"))
check_pyz = ZlibArchiveReader(str(check_pyz_path))
if "IndoSubMod_version" not in check_pyz.toc:
    raise RuntimeError("Updated version module is missing")
version_module = check_pyz.extract("IndoSubMod_version")
if "1.6.62" not in repr(version_module.co_consts):
    raise RuntimeError("Updated application version was not embedded")
print(f"Patched EXE: {output_exe}")
print(f"PYZ modules preserved: {len(check_pyz.toc)}")
print(f"CArchive entries preserved: {len(check.toc)}")
