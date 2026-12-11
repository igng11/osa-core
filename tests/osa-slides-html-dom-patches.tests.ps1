param()

# Patches OSA del engine html-dom (vendor/dom-to-pptx-osa/patches/), prueba funcional real con export.js:
# - 0002: un espejado CSS en una imagen (transform: scaleX(-1) / scaleY(-1)) se exporta
#   como flipH="1" / flipV="1" en la imagen del PPTX, nunca como rot="10800000"
#   (rotada 180 grados, al reves).
# - 0003: la caja de texto que agranda el patch 0001 conserva el borde al que esta
#   alineado el texto: un titular a la izquierda en x=64 sigue empezando en x=64.

$ErrorActionPreference = "Stop"

$OsaCore = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$ExportJs = Join-Path $OsaCore "engines\html-dom\bin\export.js"
$VendorDir = Join-Path $OsaCore "engines\html-dom\vendor\dom-to-pptx-osa"
$TestRoot = Join-Path $PSScriptRoot ".tmp-osa-slides-html-dom-patches"

function Assert-True {
    param([bool]$Condition, [string]$Message)
    if (-not $Condition) { throw "FAIL: $Message" }
}

try {
    if (Test-Path $TestRoot) { Remove-Item -LiteralPath $TestRoot -Recurse -Force }
    New-Item -ItemType Directory -Force $TestRoot | Out-Null

    # El patch esta documentado y aplicado en src y en el bundle que corre en el navegador.
    Assert-True (Test-Path -LiteralPath (Join-Path $VendorDir "patches\0002-mirror-flip-images.patch")) "falta patches/0002-mirror-flip-images.patch"
    $Upstream = Get-Content -Raw -Encoding UTF8 -LiteralPath (Join-Path $VendorDir "UPSTREAM.md")
    Assert-True ($Upstream -match "0002-mirror-flip-images") "UPSTREAM.md no documenta el patch 0002"
    Assert-True (Test-Path -LiteralPath (Join-Path $VendorDir "patches\0003-text-box-anchor-by-alignment.patch")) "falta patches/0003-text-box-anchor-by-alignment.patch"
    Assert-True ($Upstream -match "0003-text-box-anchor-by-alignment") "UPSTREAM.md no documenta el patch 0003"
    foreach ($Rel in @("dist\dom-to-pptx.bundle.js", "dist\dom-to-pptx.mjs", "dist\dom-to-pptx.cjs")) {
        $Text = Get-Content -Raw -Encoding UTF8 -LiteralPath (Join-Path $VendorDir $Rel)
        Assert-True ($Text -match "function getTransformParts") "$Rel no tiene el patch 0002 (getTransformParts)"
        Assert-True ($Text -match "function anchorTextSafeBox") "$Rel no tiene el patch 0003 (anchorTextSafeBox)"
    }
    Assert-True ((Get-Content -Raw -LiteralPath (Join-Path $VendorDir "src\utils.js")) -match "function getTransformParts") "src/utils.js no tiene el patch 0002"
    Assert-True ((Get-Content -Raw -LiteralPath (Join-Path $VendorDir "src\index.js")) -match "function anchorTextSafeBox") "src/index.js no tiene el patch 0003"

    $HtmlDir = Join-Path $TestRoot "html"
    New-Item -ItemType Directory -Force $HtmlDir | Out-Null
    $FixtureHtml = Join-Path $HtmlDir "espejado.html"
    $OutputPptx = Join-Path $TestRoot "output\espejado.pptx"

    # Una imagen por caso, en orden de DOM: normal, espejada horizontal,
    # espejada vertical, rotada 180 (debe seguir siendo rotacion), espejada + rotada 30.
    @'
<!DOCTYPE html>
<html><head><meta charset="UTF-8"><title>espejado</title></head>
<body style="margin:0">
<section class="slide" style="position:relative;width:1920px;height:1080px;background:#FFFFFF;">
  <p style="position:absolute;left:64px;top:64px;width:1792px;margin:0;font-family:sans-serif;font-size:32px;">Titular alineado a la izquierda</p>
  <p style="position:absolute;left:64px;top:160px;width:1792px;margin:0;font-family:sans-serif;font-size:32px;text-align:right;">Texto alineado a la derecha</p>
  <img data-caso="normal" src="osa-asset://cristales.uno_celeste_claro" alt="" style="position:absolute;left:64px;top:300px;width:300px;height:400px;">
  <img data-caso="flipH" src="osa-asset://cristales.uno_celeste_claro" alt="" style="position:absolute;left:424px;top:300px;width:300px;height:400px;transform:scaleX(-1);">
  <img data-caso="flipV" src="osa-asset://cristales.uno_celeste_claro" alt="" style="position:absolute;left:784px;top:300px;width:300px;height:400px;transform:scaleY(-1);">
  <img data-caso="rot180" src="osa-asset://cristales.uno_celeste_claro" alt="" style="position:absolute;left:1144px;top:300px;width:300px;height:400px;transform:rotate(180deg);">
  <img data-caso="flipH-rot30" src="osa-asset://cristales.uno_celeste_claro" alt="" style="position:absolute;left:1504px;top:300px;width:300px;height:400px;transform:rotate(30deg) scaleX(-1);">
</section>
</body></html>
'@ | Set-Content -Encoding UTF8 -LiteralPath $FixtureHtml

    & node $ExportJs $FixtureHtml --output $OutputPptx --title "Espejado" 2>&1 | Out-String | Write-Host
    Assert-True ($LASTEXITCODE -eq 0) "export.js fallo al exportar el fixture de espejado"
    Assert-True (Test-Path -LiteralPath $OutputPptx -PathType Leaf) "no se genero el PPTX del fixture de espejado"

    Add-Type -AssemblyName System.IO.Compression.FileSystem
    $Zip = [System.IO.Compression.ZipFile]::OpenRead($OutputPptx)
    try {
        $Entry = $Zip.GetEntry('ppt/slides/slide1.xml')
        $Reader = New-Object System.IO.StreamReader($Entry.Open())
        try { $SlideXml = $Reader.ReadToEnd() } finally { $Reader.Dispose() }
    } finally {
        $Zip.Dispose()
    }

    # Atributos del <a:xfrm> de cada <p:pic>, en orden de documento.
    $Pics = @([regex]::Matches($SlideXml, '<p:pic>.*?</p:pic>', 'Singleline') | ForEach-Object {
        $X = [regex]::Match($_.Value, '<a:xfrm([^>]*)>').Groups[1].Value
        [pscustomobject]@{
            FlipH = $X -match 'flipH="1"'
            FlipV = $X -match 'flipV="1"'
            Rot   = if ($X -match 'rot="(-?\d+)"') { [int]$Matches[1] } else { 0 }
        }
    })
    Assert-True ($Pics.Count -eq 5) "se esperaban 5 imagenes en la slide, hay $($Pics.Count)"

    Assert-True (-not $Pics[0].FlipH -and -not $Pics[0].FlipV -and $Pics[0].Rot -eq 0) "imagen normal: no deberia tener flip ni rotacion"
    Assert-True ($Pics[1].FlipH -and -not $Pics[1].FlipV -and $Pics[1].Rot -eq 0) "scaleX(-1): esperado flipH=1 sin rotacion (rot=$($Pics[1].Rot))"
    Assert-True (-not $Pics[2].FlipH -and $Pics[2].FlipV -and $Pics[2].Rot -eq 0) "scaleY(-1): esperado flipV=1 sin rotacion (rot=$($Pics[2].Rot))"
    Assert-True (-not $Pics[3].FlipH -and -not $Pics[3].FlipV -and $Pics[3].Rot -eq 10800000) "rotate(180deg): deberia seguir siendo rot=10800000 sin flip"
    Assert-True ($Pics[4].FlipH -and -not $Pics[4].FlipV -and $Pics[4].Rot -eq 1800000) "rotate(30deg) scaleX(-1): esperado flipH=1 con rot=1800000 (rot=$($Pics[4].Rot))"
    Assert-True (-not ($SlideXml -match 'rot="10800000"[^>]*flipH|flipH="1"[^>]*rot="10800000"')) "un espejado no deberia salir como rotacion de 180"

    # 0003: x de la caja de texto en EMU (1920 px = 9144000 EMU -> 4762,5 EMU/px).
    $Boxes = @([regex]::Matches($SlideXml, "<p:sp>.*?</p:sp>", "Singleline") | Where-Object { $_.Value -match "<a:t>" } | ForEach-Object {
        $Off = [regex]::Match($_.Value, '<a:off x="(-?\d+)" y="(-?\d+)"/><a:ext cx="(\d+)"')
        [pscustomobject]@{ Text = [regex]::Match($_.Value, "<a:t>([^<]*)</a:t>").Groups[1].Value; X = [long]$Off.Groups[1].Value; Cx = [long]$Off.Groups[3].Value }
    })
    $Left = $Boxes | Where-Object { $_.Text -like "Titular*" } | Select-Object -First 1
    $Right = $Boxes | Where-Object { $_.Text -like "Texto alineado*" } | Select-Object -First 1
    Assert-True ($null -ne $Left -and $null -ne $Right) "no se encontraron las cajas de texto del fixture"
    Assert-True ([Math]::Abs($Left.X - 304800) -le 4763) "texto a la izquierda: esperado x=64px (304800 EMU), hay $($Left.X)"
    $RightEdge = $Right.X + $Right.Cx
    Assert-True ([Math]::Abs($RightEdge - 8839200) -le 4763) "texto a la derecha: esperado borde derecho en 1856px (8839200 EMU), hay $RightEdge"

    Write-Host "PASS: el espejado CSS de imagenes se exporta como flipH/flipV, sin rotacion de 180; las cajas de texto conservan su borde de alineacion"
} finally {
    if (Test-Path $TestRoot) {
        Remove-Item -LiteralPath $TestRoot -Recurse -Force
    }
}
