# Read-only: enumerate the D7500 via Windows Shell (MTP/WPD). No driver changes.
$ErrorActionPreference = 'Continue'
$shell = New-Object -ComObject Shell.Application
$pc = $shell.NameSpace(17)
$items = @($pc.Items())
$cam = $items | Where-Object { $_.Name -match 'D7500' }
if (-not $cam) { Write-Output "D7500 not in This PC"; exit 2 }
Write-Output ("found: " + $cam.Name + "  path=" + $cam.Path)

$folder = $cam.GetFolder
Write-Output ("folder items: " + $folder.Items().Count)
foreach ($it in $folder.Items()) {
    Write-Output ("  " + $it.Name + "  [" + $it.Type + "]  " + $it.Path)
}
