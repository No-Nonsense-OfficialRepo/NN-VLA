param([string]$OutputDirectory = (Join-Path $PSScriptRoot 'github-upload'))

$ErrorActionPreference = 'Stop'
$root = (Resolve-Path -LiteralPath $PSScriptRoot).Path.TrimEnd('\')
$dist = Join-Path $root 'dist'
$setupZip = Join-Path $dist 'NN-VLA-Prepare-this-PC-Windows-x64.zip'
$native = Join-Path $root 'vendor\vla'
$nativeManifest = Get-Content -LiteralPath (Join-Path $native 'manifest.json') -Raw | ConvertFrom-Json
if (-not (Test-Path -LiteralPath $setupZip -PathType Leaf)) { throw 'Run build-prepare-pc.ps1 before packaging.' }
$manifest = Get-Content -LiteralPath (Join-Path $dist 'manifest.json') -Raw | ConvertFrom-Json
$validation = Get-Content -LiteralPath (Join-Path $dist 'validation.json') -Raw | ConvertFrom-Json
$version = [string]$manifest.version
if ($version -notmatch '^\d+\.\d+\.\d+$') { throw 'Invalid build version in dist/manifest.json.' }
$exe = Join-Path $dist ([string]$manifest.executable)
if (-not (Test-Path -LiteralPath $exe -PathType Leaf)) { throw 'The current EXE is missing.' }
$hash = (Get-FileHash -LiteralPath $exe -Algorithm SHA256).Hash.ToLowerInvariant()
if ($hash -ne $manifest.sha256 -or $hash -ne $validation.exe_sha256 -or
    $version -ne $validation.version) {
    throw 'The EXE, manifest, and validation record do not match.'
}

$rootFiles = @(
    '.gitignore', '.gitattributes', 'README.md', 'LICENSE',
    'SOURCE-PROVENANCE.md', 'THIRD_PARTY_NOTICES.md',
    'GITHUB_UPLOAD.md', 'RELEASE_NOTES.md', 'requirements.txt',
    'build-requirements.lock', 'build.ps1', 'portable.spec.in',
    'package-github.ps1', 'build-prepare-pc.ps1', 'PREPARE-PC.md'
)
$sourceFiles = [System.Collections.Generic.List[string]]::new()
foreach ($name in $rootFiles) {
    $path = Join-Path $root $name
    if (-not (Test-Path -LiteralPath $path -PathType Leaf)) { throw "Missing source file: $name" }
    $sourceFiles.Add($path)
}
$nativeFiles = @('manifest.json') + @($nativeManifest.files.PSObject.Properties.Name)
foreach ($name in $nativeFiles) {
    $path = Join-Path $native $name
    if (-not (Test-Path -LiteralPath $path -PathType Leaf)) { throw "Missing native VLA file: $name" }
    if ($name -ne 'manifest.json' -and (Get-FileHash -LiteralPath $path).Hash -ne $nativeManifest.files.$name) {
        throw "Native VLA file failed verification: $name"
    }
    $sourceFiles.Add($path)
}
$allowedExtensions = @('.py', '.qml', '.svg', '.png', '.ico', '.ttf', '.txt', '.md')
foreach ($directory in @('src', 'hooks', 'tests', 'licenses')) {
    $path = Join-Path $root $directory
    foreach ($item in (Get-ChildItem -LiteralPath $path -File -Recurse -Force)) {
        if ($item.FullName -match '([\\/])__pycache__([\\/])' -or $item.Extension -in @('.pyc', '.pyo')) { continue }
        if ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw "Unexpected link: $($item.FullName)" }
        $allowed = $item.Extension.ToLowerInvariant() -in $allowedExtensions -or
                   $item.Name -eq 'qmldir' -or
                   ($directory -eq 'licenses' -and $item.Name -match '^(LICENSE|COPYING)')
        if (-not $allowed) { throw "Review unexpected source file before packaging: $($item.FullName)" }
        $sourceFiles.Add($item.FullName)
    }
}

New-Item -ItemType Directory -Force -Path $OutputDirectory | Out-Null
$output = (Resolve-Path -LiteralPath $OutputDirectory).Path.TrimEnd('\')
$sourceZip = Join-Path $output "NN-VLA-v$version-source.zip"
$previewZip = Join-Path $output "NNVLA-v$version-Portable-Windows-x64.zip"
$sourceTemp = Join-Path $output "NN-VLA-v$version-source.tmp.zip"
$previewTemp = Join-Path $output "NN-VLA-v$version-preview.tmp.zip"

Add-Type -AssemblyName System.IO.Compression
Add-Type -AssemblyName System.IO.Compression.FileSystem
function Copy-ZipStream($archive, $inputStream, [string]$entryName) {
    $entry = $archive.CreateEntry($entryName, [IO.Compression.CompressionLevel]::Optimal)
    $entryStream = $entry.Open()
    try { $inputStream.CopyTo($entryStream) }
    finally { $entryStream.Dispose(); $inputStream.Dispose() }
}
function Add-SetupEntries($archive, [string]$prefix) {
    $setup = [IO.Compression.ZipFile]::OpenRead($setupZip)
    try {
        if (-not $setup.GetEntry('Prepare this PC/Prepare this PC.exe')) { throw 'Setup ZIP is missing its EXE.' }
        $appManifest = $setup.GetEntry('Prepare this PC/_internal/app-manifest.json')
        if (-not $appManifest) { throw 'Setup ZIP is missing the app manifest.' }
        $reader = [IO.StreamReader]::new($appManifest.Open())
        try { $setupApp = $reader.ReadToEnd() | ConvertFrom-Json }
        finally { $reader.Dispose() }
        if ($setupApp.sha256 -ne $hash) { throw 'Rebuild Prepare this PC for this version of NN VLA.' }
        foreach ($name in $nativeFiles) {
            $entry = $setup.GetEntry("Prepare this PC/_internal/vendor/vla/$name")
            if (-not $entry) { throw "Setup ZIP is missing $name." }
            $stream = $entry.Open()
            try { $setupHash = [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($stream)) }
            finally { $stream.Dispose() }
            if ($setupHash -ne (Get-FileHash -LiteralPath (Join-Path $native $name)).Hash) {
                throw "Setup ZIP has a different native VLA file: $name"
            }
        }
        foreach ($entry in $setup.Entries) {
            if (-not $entry.Name -or $entry.FullName -eq 'Prepare this PC/README.txt') { continue }
            if ($entry.FullName -notmatch '^Prepare this PC/' -or $entry.FullName -match '(^|/)\.\.(/|$)|\\|:') {
                throw "Unexpected setup ZIP entry: $($entry.FullName)"
            }
            Copy-ZipStream $archive ($entry.Open()) "$prefix/$($entry.FullName)"
        }
    } finally { $setup.Dispose() }
}
function Write-Zip([string]$path, [object[]]$files, [string]$prefix, [bool]$portable = $false) {
    $stream = [IO.File]::Open($path, [IO.FileMode]::Create, [IO.FileAccess]::Write)
    $archive = [IO.Compression.ZipArchive]::new($stream, [IO.Compression.ZipArchiveMode]::Create)
    try {
        foreach ($file in $files) {
            $fullPath = [IO.Path]::GetFullPath([string]$file)
            $relative = [IO.Path]::GetRelativePath($root, $fullPath).Replace('\', '/')
            if ($relative.StartsWith('../') -or $relative -eq '..') { throw "File outside project: $fullPath" }
            if ($portable) {
                if ($fullPath -eq $exe) { $relative = $manifest.executable }
                elseif ($relative -eq 'PREPARE-PC.md') { $relative = 'Read me.txt' }
                else { $relative = "Prepare this PC/Documentation/$([IO.Path]::GetFileName($fullPath))" }
            }
            Copy-ZipStream $archive ([IO.File]::OpenRead($fullPath)) "$prefix/$relative"
        }
        if ($portable) { Add-SetupEntries $archive $prefix }
    } finally { $archive.Dispose(); $stream.Dispose() }
}

$sortedSource = @($sourceFiles | Sort-Object)
Write-Zip $sourceTemp $sortedSource "NN-VLA-v$version"
$releaseFiles = @(
    $exe, (Join-Path $dist 'validation.json'),
    (Join-Path $root 'PREPARE-PC.md'), (Join-Path $root 'RELEASE_NOTES.md'),
    (Join-Path $root 'SOURCE-PROVENANCE.md'), (Join-Path $root 'THIRD_PARTY_NOTICES.md')
) + @(Get-ChildItem -LiteralPath (Join-Path $root 'src\lantool\qt\assets\fonts') -File -Filter '*-OFL.txt' | ForEach-Object FullName)
Write-Zip $previewTemp $releaseFiles "NN-VLA-v$version-Portable" $true

Move-Item -LiteralPath $sourceTemp -Destination $sourceZip -Force
Move-Item -LiteralPath $previewTemp -Destination $previewZip -Force
$lines = @($sourceZip, $previewZip, $setupZip) | ForEach-Object {
    "$( (Get-FileHash -LiteralPath $_ -Algorithm SHA256).Hash.ToLowerInvariant() )  $(Split-Path -Leaf $_)"
}
$lines | Set-Content -LiteralPath (Join-Path $output 'SHA256SUMS.txt') -Encoding utf8
@($sortedSource | ForEach-Object { [IO.Path]::GetRelativePath($root, $_).Replace('\', '/') }) |
    Set-Content -LiteralPath (Join-Path $output 'source-file-list.txt') -Encoding utf8
Get-Item -LiteralPath $sourceZip, $previewZip | Select-Object Name, Length
