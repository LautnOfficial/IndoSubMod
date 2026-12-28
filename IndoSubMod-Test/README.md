# IndoSubMod Test 1.6.67

The source snapshot in `source/` includes the test banner and window titles. Run `source/build_setup_exe.ps1` in Windows PowerShell to build the test installer. Use a separate test environment because the installer shares the release installation paths.

`build.ps1` builds only the Lite launcher. The scripts in `patches/` are historical PyInstaller patch utilities that require an existing executable. The portable runtime and intermediate archives are excluded.
