# Sets up this laptop for Business with Yamini. Safe to run again. Never deletes anything.
$ErrorActionPreference = "Continue"; $R = Split-Path $PSScriptRoot -Parent; Set-Location $R
function Need($cmd, $id) { if (-not (Get-Command $cmd -ErrorAction SilentlyContinue)) { Write-Host "Installing $id"; winget install --id $id -e --accept-source-agreements --accept-package-agreements } }
Need git Git.Git; Need node OpenJS.NodeJS.LTS; Need uv astral-sh.uv; Need ffmpeg Gyan.FFmpeg
if (-not (Test-Path "$env:ProgramFiles\Google\Chrome\Application\chrome.exe")) { winget install --id Google.Chrome -e --accept-source-agreements --accept-package-agreements }
if (-not (Get-ChildItem "$env:ProgramFiles\Blender Foundation\Blender 5.*\blender.exe" -ErrorAction SilentlyContinue)) { winget install --id BlenderFoundation.Blender -e --accept-source-agreements --accept-package-agreements }
$env:Path = [Environment]::GetEnvironmentVariable("Path", "Machine") + ";" + [Environment]::GetEnvironmentVariable("Path", "User")

# Telugu text and the rupee sign need this
[Environment]::SetEnvironmentVariable("PYTHONUTF8", "1", "User"); $env:PYTHONUTF8 = "1"

# Python folders: "main" for pictures and numbers, "align" for exact word times
foreach ($v in "main", "align") {
  if (-not (Test-Path ".venvs\$v\Scripts\python.exe")) { uv venv --python 3.12 ".venvs\$v" }
  uv pip install --python ".venvs\$v\Scripts\python.exe" -r "setup\requirements-$v.txt"
}

# Footage links for the long-video project (junctions, no admin needed)
$Y = Join-Path $R "Business with Yamini\Business with Yamini - YouTube"
$L = @{ "ipl" = @("01-ipl-how-teams-earn", "audio", "brand", "footage"); "phonepe" = @("02-phonepe-how-it-earns", "audio", "brand", "footage", "scenes") }
foreach ($k in $L.Keys) { $d = Join-Path $Y "engine\public\$k"; New-Item -ItemType Directory -Force $d | Out-Null
  foreach ($s in $L[$k][1..9]) { if ($s -and -not (Test-Path "$d\$s")) { New-Item -ItemType Junction -Path "$d\$s" -Target (Join-Path $Y "$($L[$k][0])\$s") | Out-Null } } }

# Remotion (video code) parts
foreach ($p in (Join-Path $Y "engine"), (Join-Path $R "Telugu-Business-Reels\build")) { Push-Location $p; if (Test-Path package-lock.json) { npm ci --no-audit --no-fund } else { npm install --no-audit --no-fund }; Pop-Location }

# Claude skills, guide and cover brand. Files that already exist are kept.
$C = Join-Path $env:USERPROFILE ".claude"; New-Item -ItemType Directory -Force "$C\skills", "$C\ig-cover\brands" | Out-Null
Get-ChildItem "setup\claude-files\skills" -Directory | ForEach-Object { if (-not (Test-Path "$C\skills\$($_.Name)")) { Copy-Item $_.FullName "$C\skills\$($_.Name)" -Recurse } }
if (-not (Test-Path "$C\video-editing-guide.md")) { Copy-Item "setup\claude-files\video-editing-guide.md" "$C\video-editing-guide.md" }
$F = ([Uri](Join-Path $R "extras\fonts")).AbsoluteUri
$J = (Get-Content "setup\claude-files\ig-cover-brands\yamini.json" -Raw -Encoding UTF8).Replace("__FONTS__", $F)
[IO.File]::WriteAllText("$C\ig-cover\brands\yamini.json", $J, (New-Object Text.UTF8Encoding $false))

# 3D people add-on for Blender
$B = Get-ChildItem "$env:ProgramFiles\Blender Foundation\Blender 5.*" -Directory -ErrorAction SilentlyContinue | Sort-Object Name | Select-Object -Last 1
if ($B) { $ver = $B.Name.Replace("Blender ", ""); $E = "$env:APPDATA\Blender Foundation\Blender\$ver\extensions"; Write-Host "Blender $ver"
  New-Item -ItemType Directory -Force "$E\blender_org", "$E\.user\blender_org\mpfb" | Out-Null
  if (-not (Test-Path "$E\blender_org\mpfb")) { Copy-Item "setup\blender-addon\mpfb" "$E\blender_org\mpfb" -Recurse }
  Copy-Item "setup\blender-addon\mpfb-user-data\data" "$E\.user\blender_org\mpfb\" -Recurse -Force
  & "$($B.FullName)\blender.exe" -b --python-expr "import bpy; bpy.ops.preferences.addon_enable(module='bl_ext.blender_org.mpfb'); bpy.ops.wm.save_userpref(); print('MPFB OK')"
} else { Write-Host "Blender was not found. Install Blender 5.3, then run this again." }
Write-Host "Setup finished. Read the lines above for errors, then do the test pictures in START-HERE.md."
