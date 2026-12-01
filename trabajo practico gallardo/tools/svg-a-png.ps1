# Renderiza los SVG a PNG de alta resolución usando Edge headless.
param(
    [string]$Origen = "D:\RESTAURANTE-APP-1\trabajo practico gallardo\diagramas",
    [string]$Escala = "2"
)
$edge = "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
$tmp = Join-Path $env:TEMP "svg-render"
New-Item -ItemType Directory -Force -Path $tmp | Out-Null

Get-ChildItem $Origen -Filter *.svg | ForEach-Object {
    $svg = $_
    $html = Join-Path $tmp "wrapper.html"
    $contenido = @"
<!DOCTYPE html><html><head><meta charset="utf-8"><style>
html,body{margin:0;padding:0;background:#ffffff;overflow:hidden}
img{display:block}
</style></head><body><img src="file:///$($svg.FullName.Replace('\','/'))"></body></html>
"@
    Set-Content -Path $html -Value $contenido -Encoding UTF8

    # obtener dimensiones del svg
    $raw = Get-Content $svg.FullName -Raw
    $w = 1200; $h = 800
    if ($raw -match 'width="(\d+)"' ) { $w = [int]$Matches[1] }
    if ($raw -match '<svg[^>]*height="(\d+)"') { $h = [int]$Matches[1] }

    $salida = [System.IO.Path]::ChangeExtension($svg.FullName, ".png")
    & $edge --headless=new --disable-gpu --no-sandbox --hide-scrollbars `
        --screenshot="$salida" --window-size="$w,$h" --force-device-scale-factor=$Escala `
        "file:///$($html.Replace('\','/'))" 2>&1 | Out-Null
    Start-Sleep -Milliseconds 900
    if (Test-Path $salida) {
        $kb = [math]::Round((Get-Item $salida).Length / 1KB)
        Write-Output ("OK  {0}  ({1} KB)" -f $svg.BaseName, $kb)
    } else {
        Write-Output ("FALLO {0}" -f $svg.BaseName)
    }
}
