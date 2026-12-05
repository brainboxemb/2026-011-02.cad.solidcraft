<#
.SYNOPSIS
    Install the exact Forge revision pinned by this CAD repository.
.DESCRIPTION
    Reads dependencies.forge.version and dependencies.solidcraft.version from
    ci.yml. Production uses a release tag; exp uses an exact Forge DEV
    root-package commit with a milestone label.
#>
[CmdletBinding()]
param()

$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot
$configPath = Join-Path $root 'ci.yml'

if (-not (Test-Path -LiteralPath $configPath -PathType Leaf)) {
    throw "Missing $configPath"
}
if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    throw 'Python must be available in the active environment.'
}

$source = Get-Content -LiteralPath $configPath -Raw
$forgeMatch = [regex]::Match(
    $source,
    '(?ms)^  forge:\s*\r?\n(?<body>.*?)(?=^  solidcraft:)'
)
if (-not $forgeMatch.Success) {
    throw 'Missing dependencies.forge in ci.yml'
}
$forge = $forgeMatch.Groups['body'].Value

function Read-ForgeValue([string]$Name, [switch]$Optional) {
    $match = [regex]::Match(
        $forge,
        "(?m)^    $([regex]::Escape($Name)):\s*(\S+)\s*$"
    )
    if (-not $match.Success) {
        if ($Optional) { return $null }
        throw "Missing dependencies.forge.$Name in ci.yml"
    }
    return $match.Groups[1].Value.Trim()
}

$repository = Read-ForgeValue 'repository'
$version = Read-ForgeValue 'version'

$snapshot = Read-ForgeValue 'snapshot' -Optional
if ($snapshot) {
    if ($repository -ne 'brainboxemb/lib.py.cad.forge.DEV' -or
        $snapshot -cnotmatch '^step[0-9]{4} '^v\d+\.\d+\.\d+$') {
    throw "Forge version must be a v-prefixed release tag; found $version"
}

$remote = "https://github.com/$repository.git"
$install = "git+$remote@$version#subdirectory=cadlib"

& python -m pip install --disable-pip-version-check --no-deps --upgrade --force-reinstall $install
if ($LASTEXITCODE -ne 0) {
    throw "Failed to install Forge $version"
}

$expectedPackageVersion = $version.Substring(1)
$actualPackageVersion = (& python -c "from importlib.metadata import version; print(version('scpf'))").Trim()
if ($LASTEXITCODE -ne 0 -or $actualPackageVersion -ne $expectedPackageVersion) {
    throw "SCPF version mismatch: expected $expectedPackageVersion, found $actualPackageVersion"
}

$solidcraftMatch = [regex]::Match(
    $source,
    '(?ms)^  solidcraft:\s*\r?\n(?<body>.*?)(?=^\S|\z)'
)
if (-not $solidcraftMatch.Success) {
    throw 'Missing dependencies.solidcraft in ci.yml'
}
$scVersionMatch = [regex]::Match(
    $solidcraftMatch.Groups['body'].Value,
    '(?m)^    version:\s*(\S+)\s*$'
)
if (-not $scVersionMatch.Success) {
    throw 'Missing dependencies.solidcraft.version in ci.yml'
}
$expectedSolidCraft = $scVersionMatch.Groups[1].Value.Trim()
$qualifiedSolidCraft = (& python -c "from scpf.version import TESTED_SOLIDCRAFT_VERSION; print(TESTED_SOLIDCRAFT_VERSION)").Trim()
if ($LASTEXITCODE -ne 0 -or $qualifiedSolidCraft -ne $expectedSolidCraft) {
    throw "Forge $version qualifies SolidCraft $qualifiedSolidCraft, but ci.yml pins $expectedSolidCraft"
}

Write-Host "Ready: Forge $version (SCPF $actualPackageVersion)"
Write-Host "Qualified SolidCraft: $qualifiedSolidCraft"
 -or $version -cnotmatch '^[0-9a-f]{40} '^v\d+\.\d+\.\d+$') {
    throw "Forge version must be a v-prefixed release tag; found $version"
}

$remote = "https://github.com/$repository.git"
$install = "git+$remote@$version#subdirectory=cadlib"

& python -m pip install --disable-pip-version-check --no-deps --upgrade --force-reinstall $install
if ($LASTEXITCODE -ne 0) {
    throw "Failed to install Forge $version"
}

$expectedPackageVersion = $version.Substring(1)
$actualPackageVersion = (& python -c "from importlib.metadata import version; print(version('scpf'))").Trim()
if ($LASTEXITCODE -ne 0 -or $actualPackageVersion -ne $expectedPackageVersion) {
    throw "SCPF version mismatch: expected $expectedPackageVersion, found $actualPackageVersion"
}

$solidcraftMatch = [regex]::Match(
    $source,
    '(?ms)^  solidcraft:\s*\r?\n(?<body>.*?)(?=^\S|\z)'
)
if (-not $solidcraftMatch.Success) {
    throw 'Missing dependencies.solidcraft in ci.yml'
}
$scVersionMatch = [regex]::Match(
    $solidcraftMatch.Groups['body'].Value,
    '(?m)^    version:\s*(\S+)\s*$'
)
if (-not $scVersionMatch.Success) {
    throw 'Missing dependencies.solidcraft.version in ci.yml'
}
$expectedSolidCraft = $scVersionMatch.Groups[1].Value.Trim()
$qualifiedSolidCraft = (& python -c "from scpf.version import TESTED_SOLIDCRAFT_VERSION; print(TESTED_SOLIDCRAFT_VERSION)").Trim()
if ($LASTEXITCODE -ne 0 -or $qualifiedSolidCraft -ne $expectedSolidCraft) {
    throw "Forge $version qualifies SolidCraft $qualifiedSolidCraft, but ci.yml pins $expectedSolidCraft"
}

Write-Host "Ready: Forge $version (SCPF $actualPackageVersion)"
Write-Host "Qualified SolidCraft: $qualifiedSolidCraft"
) {
        throw 'Forge DEV requires a milestone and an exact commit SHA.'
    }
    $install = "git+https://github.com/$repository.git@$version"
    & python -m pip install --disable-pip-version-check --no-deps --upgrade --force-reinstall $install
    if ($LASTEXITCODE -ne 0) { throw "Failed to install Forge DEV $version" }
    $installedCommit = (& python -c "import json; from importlib.metadata import distribution; import forge; print(json.loads(distribution('forge-dev').read_text('direct_url.json'))['vcs_info']['commit_id'])").Trim()
    if ($LASTEXITCODE -ne 0 -or $installedCommit -ne $version) {
        throw "Forge DEV commit mismatch: expected $version, found $installedCommit"
    }
    Write-Host "Ready: Forge DEV $snapshot ($version); native runtime qualification is performed by CI."
    return
}

if ($version -notmatch '^v\d+\.\d+\.\d+$') {
    throw "Forge version must be a v-prefixed release tag; found $version"
}

$remote = "https://github.com/$repository.git"
$install = "git+$remote@$version#subdirectory=cadlib"

& python -m pip install --disable-pip-version-check --no-deps --upgrade --force-reinstall $install
if ($LASTEXITCODE -ne 0) {
    throw "Failed to install Forge $version"
}

$expectedPackageVersion = $version.Substring(1)
$actualPackageVersion = (& python -c "from importlib.metadata import version; print(version('scpf'))").Trim()
if ($LASTEXITCODE -ne 0 -or $actualPackageVersion -ne $expectedPackageVersion) {
    throw "SCPF version mismatch: expected $expectedPackageVersion, found $actualPackageVersion"
}

$solidcraftMatch = [regex]::Match(
    $source,
    '(?ms)^  solidcraft:\s*\r?\n(?<body>.*?)(?=^\S|\z)'
)
if (-not $solidcraftMatch.Success) {
    throw 'Missing dependencies.solidcraft in ci.yml'
}
$scVersionMatch = [regex]::Match(
    $solidcraftMatch.Groups['body'].Value,
    '(?m)^    version:\s*(\S+)\s*$'
)
if (-not $scVersionMatch.Success) {
    throw 'Missing dependencies.solidcraft.version in ci.yml'
}
$expectedSolidCraft = $scVersionMatch.Groups[1].Value.Trim()
$qualifiedSolidCraft = (& python -c "from scpf.version import TESTED_SOLIDCRAFT_VERSION; print(TESTED_SOLIDCRAFT_VERSION)").Trim()
if ($LASTEXITCODE -ne 0 -or $qualifiedSolidCraft -ne $expectedSolidCraft) {
    throw "Forge $version qualifies SolidCraft $qualifiedSolidCraft, but ci.yml pins $expectedSolidCraft"
}

Write-Host "Ready: Forge $version (SCPF $actualPackageVersion)"
Write-Host "Qualified SolidCraft: $qualifiedSolidCraft"
