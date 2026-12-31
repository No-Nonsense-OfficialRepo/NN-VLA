param(
    [string]$NativePackage = (Join-Path $PSScriptRoot 'vendor\vla'),
    [string]$Python = 'py'
)

$ErrorActionPreference = 'Stop'
$project = $PSScriptRoot
$native = (Resolve-Path -LiteralPath $NativePackage).Path
$source = Join-Path $project 'src'
$stage = Join-Path $project ('build\prepare-pc-' + [guid]::NewGuid().ToString('N'))
$output = Join-Path $project 'dist'
$name = 'Prepare this PC'
$package = Join-Path $stage $name
$exe = Join-Path $package "$name.exe"
$zipName = 'NN-VLA-Prepare-this-PC-Windows-x64.zip'
$temporaryZip = Join-Path $stage $zipName
New-Item -ItemType Directory -Path $stage -Force | Out-Null
$appManifest = Join-Path $output 'manifest.json'
if (-not (Test-Path -LiteralPath $appManifest -PathType Leaf)) { throw 'Build NN VLA first.' }
$setupManifest = Join-Path $stage 'app-manifest.json'
Copy-Item -LiteralPath $appManifest -Destination $setupManifest

$runtime = & $Python -c 'import struct, sys, PyInstaller; print(f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro} {struct.calcsize(chr(80)) * 8} {PyInstaller.__version__}", flush=True); print(sys.base_prefix)'
if ($LASTEXITCODE -ne 0 -or $runtime[0] -ne '3.15.0 64 6.22.3') {
    throw 'Use the Windows x64 Python 3.15.0 build environment with PyInstaller 6.22.3.'
}

$buildArguments = @(
    '-m', 'PyInstaller', '--onedir', '--console', '--noupx',
    '--name', $name, '--paths', $source, '--distpath', $stage,
    '--workpath', (Join-Path $stage 'work'), '--specpath', $stage,
    '--exclude-module', 'PySide6', '--exclude-module', 'PIL', '--exclude-module', 'tkinter',
    '--icon', (Join-Path $source 'lantool\qt\assets\launcher-icon.ico'),
    '--add-data', "$native;vendor/vla",
    '--add-data', "$setupManifest;."
)
foreach ($dll in @('python3.dll', 'abi3t-compat\python3t.dll')) {
    $path = Join-Path $runtime[1] $dll
    if (Test-Path -LiteralPath $path -PathType Leaf) { $buildArguments += @('--add-binary', "$path;.") }
}
& $Python @buildArguments (Join-Path $source 'vla_app\prepare_pc.py')
if ($LASTEXITCODE -ne 0 -or -not (Test-Path -LiteralPath $exe -PathType Leaf)) { throw 'Setup build failed.' }

& $exe --validate-package
if ($LASTEXITCODE -ne 0) { throw 'The packaged service and driver did not pass verification.' }

Copy-Item -LiteralPath (Join-Path $project 'PREPARE-PC.md') -Destination (Join-Path $package 'README.txt')
Copy-Item -LiteralPath (Join-Path $project 'LICENSE'), (Join-Path $project 'licenses') -Destination $package -Recurse

Add-Type -AssemblyName System.IO.Compression.FileSystem
[IO.Compression.ZipFile]::CreateFromDirectory($package, $temporaryZip, [IO.Compression.CompressionLevel]::Optimal, $true)
New-Item -ItemType Directory -Path $output -Force | Out-Null
$zip = Join-Path $output $zipName
Move-Item -LiteralPath $temporaryZip -Destination $zip -Force
$buildRoot = (Resolve-Path -LiteralPath (Join-Path $project 'build')).Path
$stagePath = (Resolve-Path -LiteralPath $stage).Path
if ((Split-Path -Parent $stagePath) -eq $buildRoot -and
    (Split-Path -Leaf $stagePath) -match '^prepare-pc-[0-9a-f]{32}$' -and
    -not ((Get-Item -LiteralPath $stagePath).Attributes -band [IO.FileAttributes]::ReparsePoint)) {
    Remove-Item -LiteralPath $stagePath -Recurse -Force
}
Get-Item -LiteralPath $zip | Select-Object FullName, Length
Get-FileHash -LiteralPath $zip -Algorithm SHA256
