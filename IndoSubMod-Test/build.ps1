$ErrorActionPreference = 'Stop'
$dir = Split-Path -Parent $MyInvocation.MyCommand.Path
$csc = Join-Path $env:WINDIR 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'
if (-not (Test-Path $csc)) { $csc = Join-Path $env:WINDIR 'Microsoft.NET\Framework\v4.0.30319\csc.exe' }
if (-not (Test-Path $csc)) { throw 'The Windows .NET Framework C# compiler was not found.' }
$icon = Join-Path $dir 'IndoSubMod.ico'
$exe = Join-Path $dir 'IndoSubModLite.exe'
& $csc /nologo /target:winexe /platform:anycpu /optimize+ "/out:$exe" "/win32icon:$icon" /reference:System.Windows.Forms.dll (Join-Path $dir 'IndoSubModLite.cs')
if ($LASTEXITCODE -ne 0) { throw "Lite launcher compilation failed: $LASTEXITCODE" }
Write-Host "Built IndoSubMod Lite: $exe"

