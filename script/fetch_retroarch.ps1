# Télécharge RetroArch (portable) et les 4 cores dans ./RetroArch
$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"
$RA_VERSION = "1.19.1"          # change ici pour une version plus récente
$BASE = "https://buildbot.libretro.com"
$CORES = @("nestopia", "snes9x", "mupen64plus_next", "mgba")

New-Item -ItemType Directory -Force RetroArch/cores | Out-Null

Invoke-WebRequest "$BASE/stable/$RA_VERSION/windows/x86_64/RetroArch.7z" -OutFile ra.7z
7z x ra.7z -otmp_ra -y | Out-Null
$exe = Get-ChildItem tmp_ra -Recurse -Filter retroarch.exe | Select-Object -First 1
if (-not $exe) { throw "retroarch.exe introuvable dans l'archive" }
Copy-Item "$($exe.DirectoryName)\*" RetroArch -Recurse -Force
Remove-Item ra.7z, tmp_ra -Recurse -Force

foreach ($c in $CORES) {
    Invoke-WebRequest "$BASE/nightly/windows/x86_64/latest/${c}_libretro.dll.zip" -OutFile "$c.zip"
    Expand-Archive "$c.zip" -DestinationPath RetroArch/cores -Force
    Remove-Item "$c.zip"
}
Write-Host "RetroArch $RA_VERSION + cores installés."
