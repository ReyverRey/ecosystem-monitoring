$ErrorActionPreference = "Stop"
$src = "C:\Users\Angel\air-quality-belarus\docs\Презентация - Мониторинг экосистемы.pptx"
$out = "C:\Users\Angel\air-quality-belarus\docs\preview"
Get-Process POWERPNT -ErrorAction SilentlyContinue | Stop-Process -Force
Start-Sleep -Seconds 1
New-Item -ItemType Directory -Force -Path $out | Out-Null
Get-ChildItem $out -Filter *.png | Remove-Item -Force
$app = New-Object -ComObject PowerPoint.Application
$pres = $app.Presentations.Open($src, $true, $false, $false)
for ($i = 1; $i -le $pres.Slides.Count; $i++) {
    $pres.Slides.Item($i).Export("$out\slide$i.png", "PNG", 1600, 900)
}
$pres.Close()
$app.Quit()
Write-Output "exported"
