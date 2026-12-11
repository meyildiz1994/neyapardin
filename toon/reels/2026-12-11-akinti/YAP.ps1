# Bu reel'i PC'de baştan sona üretir: ses -> render -> miks -> final.mp4 -> kare taraması.  Çalıştır: toon\pipeline\toon içinden
#   powershell -ExecutionPolicy Bypass -File ..\..\reels\2026-12-11-akinti\YAP.ps1 -Mp3Url "<ElevenLabs mp3 linki>"
param([string]$Mp3Url = '', [int]$Samples = 16)
$ErrorActionPreference = 'Stop'
$k = (Get-Location).Path; $R = (Resolve-Path "$PSScriptRoot").Path
$py = (Resolve-Path "$k\..\..\.venv\Scripts\python.exe").Path
. "$k\..\..\env.ps1" | Out-Null
if ($Mp3Url -and -not (Test-Path "$R\voice.wav")) {
  Invoke-WebRequest -Uri $Mp3Url -OutFile "$R\voice.mp3"
  ffmpeg -y -v error -i "$R\voice.mp3" -ar 48000 -ac 1 "$R\voice.wav"
}
.\toon_render_all.ps1 -Reel $R -Name full_v1 -Samples $Samples -World -Audio "$R\voice.wav"
& $py toon_mix.py $R --voice "$R\voice.wav" --cues "$R\cues.csv"
$v = Get-ChildItem "$R\toon\full_v1*.mp4" | Where-Object { $_.Name -notmatch 'BOZUK' } | Select-Object -First 1
if (-not $v) { "VIDEO YOK veya BOZUK"; exit 1 }
ffmpeg -y -v error -i $v.FullName -i "$R\sound\final_mix.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest "$R\final.mp4"
& $py kare_tarama.py "$R\final.mp4"
