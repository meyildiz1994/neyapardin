# Uzun video u02 (yatay, ~7 dk) PC'de baştan sona: 10 bölüm sesi indir -> voice.wav -> render (ikişerli kare) -> miks -> final.mp4 -> kare taraması.
# Çalıştır: toon\pipeline\toon içinden
#   powershell -ExecutionPolicy Bypass -File ..\..\uzun\2026-12-19-deprem\YAP.ps1
# Ses linkleri: reel klasöründe urls.txt, her satır "b00 <mp3 linki>" (commit edilmez, linkler birkaç saatte geçersiz olur).
# Yarıda kalırsa aynı komutu tekrar çalıştır: biten kareler atlanır.
param([int]$Samples = 16, [int]$Step = 2)
$ErrorActionPreference = 'Stop'
$k = (Get-Location).Path; $R = (Resolve-Path "$PSScriptRoot").Path
$py = (Resolve-Path "$k\..\..\.venv\Scripts\python.exe").Path
. "$k\..\..\env.ps1" | Out-Null
$env:TOON_ASPECT = 'h'
if (-not (Test-Path "$R\voice.wav")) {
  Get-Content "$R\urls.txt" | Where-Object { $_.Trim() } | ForEach-Object {
    $n, $u = $_.Trim() -split '\s+', 2
    if (-not (Test-Path "$R\$n\voice.mp3")) { Invoke-WebRequest -Uri $u -OutFile "$R\$n\voice.mp3" }
  }
  Push-Location $R; & $py ses_birlestir.py; Pop-Location
}
.\toon_render_all.ps1 -Reel $R -Name full_v1 -Samples $Samples -World -Audio "$R\voice.wav" -Step $Step
& $py toon_mix.py $R --voice "$R\voice.wav" --cues "$R\cues.csv"
$v = Get-ChildItem "$R\toon\full_v1*.mp4" | Where-Object { $_.Name -notmatch 'BOZUK' } | Select-Object -First 1
if (-not $v) { "VIDEO YOK veya BOZUK"; exit 1 }
ffmpeg -y -v error -i $v.FullName -i "$R\sound\final_mix.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest "$R\final.mp4"
& $py kare_tarama.py "$R\final.mp4"
