# PowerShell 7. Rebuild a fresh, self-contained body portability kit.
# Python 3.12 wheels used for this release: numpy==2.3.5 Pillow==13.0.0 shapely==2.2.0 xatlas==0.0.11
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$Blender,
    [Parameter(Mandatory)][string]$Python,
    [Parameter(Mandatory)][string]$NewFolder
)
$ErrorActionPreference='Stop'
$env:PYTHONIOENCODING='utf-8'
$env:PYTHONDONTWRITEBYTECODE='1'
$src=Join-Path (Split-Path -Parent $PSScriptRoot) 'Nivea_V6.10.blend'
if (-not (Test-Path -LiteralPath $src -PathType Leaf)) {throw "V6.10 blend missing"}
if (Test-Path -LiteralPath $NewFolder) {throw 'Choose a new output folder. No existing files were changed.'}
& $Python -c 'import numpy,shapely,xatlas,PIL'
if ($LASTEXITCODE) {throw 'Missing Python requirements. Check versions in script header.'}
$root=[IO.Directory]::CreateDirectory($NewFolder).FullName
$scratch=[IO.Directory]::CreateDirectory((Join-Path $root 'work')).FullName
$kit=[IO.Directory]::CreateDirectory((Join-Path $root 'transfer')).FullName
$stage=Join-Path $scratch 'stage.blend'
function Invoke-NiveaBlenderStep([string]$Project,[string]$Name,[string[]]$Options) {
    & $Blender --background --factory-startup --disable-autoexec $Project --python-exit-code 1 -P (Join-Path $PSScriptRoot $Name) -- @Options
    if ($LASTEXITCODE) {throw "Failed at $Name"}
}
function Invoke-NiveaDataStep([string]$Name,[string[]]$Options) {
    & $Python (Join-Path $PSScriptRoot $Name) @Options
    if ($LASTEXITCODE) {throw "Failed at $Name"}
}
Invoke-NiveaBlenderStep $src 'stage610.py' @($scratch)
foreach ($task in @('pack610.py','separate610.py','checkatlas610.py')) {
    Invoke-NiveaDataStep $task @($scratch)
}
Invoke-NiveaBlenderStep $stage 'bake610.py' @($scratch,$kit)
Invoke-NiveaBlenderStep $src 'gutter610.py' @($scratch,$kit)
Invoke-NiveaDataStep 'colorstats610.py' @($kit,$scratch)
Invoke-NiveaDataStep 'channels610.py' @($kit)
Invoke-NiveaBlenderStep $stage 'export610.py' @($scratch,$kit)
Invoke-NiveaDataStep 'binary610.py' @($scratch,$kit)
Write-Output "Ready    $kit"
