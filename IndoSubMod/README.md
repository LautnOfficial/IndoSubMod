# IndoSubMod Setup

This folder is the full installer project, kept separate from the Lite launcher.

- `IndoSubModSetup.exe` is the standalone Windows installer.
- `source/` contains the application payload sources and the installer build script.
- `documentation/` contains the bilingual user guide and changelog.

The first setup downloads Python, Python packages, and selected speech/translation models. The Lite launcher does not perform these installation steps.

To rebuild the installer, run `source/build_setup_exe.ps1` in Windows PowerShell. The generated installer is written to this folder.
