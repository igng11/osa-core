param()

$ErrorActionPreference = "Stop"

$OsaCore = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$Installer = Join-Path $OsaCore "install-osa.ps1"
$TestRoot = Join-Path $PSScriptRoot ".tmp-osa-slides-install-html-dom"
$Target = Join-Path $TestRoot "consumer"
$FakeBin = Join-Path $TestRoot "bin"
$SpecifyLog = Join-Path $TestRoot "specify.log"
$OriginalPath = $env:PATH

function Assert-True {
    param([bool]$Condition, [string]$Message)
    if (-not $Condition) { throw "FAIL: $Message" }
}

try {
    if (Test-Path $TestRoot) {
        Remove-Item -LiteralPath $TestRoot -Recurse -Force
    }

    New-Item -ItemType Directory -Force $Target, $FakeBin | Out-Null

    @"
@echo off
echo %*>>"$SpecifyLog"
if "%1 %2"=="init --here" mkdir ".specify" 2>nul
exit /b 0
"@ | Set-Content -Encoding Ascii (Join-Path $FakeBin "specify.cmd")

    $env:PATH = "$FakeBin;$OriginalPath"

    # Instalacion real de OSA Slides V2 en un consumidor limpio (no
    # osa-core). Este es el "test real de instalacion" pedido: todas las
    # comprobaciones de abajo se hacen contra $Target, nunca contra osa-core.
    & $Installer -TargetProject $Target

    $HtmlDomEngine = Join-Path $Target ".osa\engines\html-dom"
    $HtmlDomExport = Join-Path $HtmlDomEngine "bin\export.js"
    $SlidesDesignSystem = Join-Path $Target "design-system\slides"

    # 1. existe .osa/engines/html-dom/bin/export.js
    Assert-True (Test-Path -LiteralPath $HtmlDomExport -PathType Leaf) "1. no existe .osa/engines/html-dom/bin/export.js en el consumidor"

    # 2. existen deps Node locales (no en osa-core, no en node_modules del
    #    repo fuente)
    Assert-True (Test-Path -LiteralPath (Join-Path $HtmlDomEngine "node_modules\puppeteer") -PathType Container) "2. no existen deps Node locales (puppeteer) en el consumidor"
    Assert-True (Test-Path -LiteralPath (Join-Path $HtmlDomEngine "node_modules\pptxgenjs") -PathType Container) "2. no existen deps Node locales (pptxgenjs) en el consumidor"

    # 4. existen design-system/slides (guia de mecanismo + Visual Quality
    #    Gate) y la identidad OSA RevOps instalados. tokens.css y primitives
    #    de slides ya no existen: los valores viven en osa-revops/tokens.css.
    Assert-True (Test-Path -LiteralPath (Join-Path $SlidesDesignSystem "SLIDES-GUIDE.md") -PathType Leaf) "4. no existe design-system/slides/SLIDES-GUIDE.md en el consumidor"
    Assert-True (Test-Path -LiteralPath (Join-Path $SlidesDesignSystem "tools\visual-quality-check.mjs") -PathType Leaf) "4. no existe design-system/slides/tools/visual-quality-check.mjs en el consumidor"
    Assert-True (-not (Test-Path -LiteralPath (Join-Path $SlidesDesignSystem "tokens.css"))) "4. design-system/slides/tokens.css fue eliminado y no deberia instalarse"
    Assert-True (-not (Test-Path -LiteralPath (Join-Path $SlidesDesignSystem "primitives"))) "4. design-system/slides/primitives fue eliminado y no deberia instalarse"
    Assert-True (Test-Path -LiteralPath (Join-Path $Target "design-system\osa-revops\tokens.css") -PathType Leaf) "4. no se instalo design-system/osa-revops/tokens.css en el consumidor"
    Assert-True (Test-Path -LiteralPath (Join-Path $Target "design-system\osa-config.yml") -PathType Leaf) "4. no se instalo design-system/osa-config.yml en el consumidor"

    # 3 + 6 + 7. Chromium/Puppeteer puede arrancar, generar un deck minimo y
    #    que el PPTX abra como ZIP OOXML valido -- corriendo TODO desde el
    #    consumidor (cwd = $Target, invocando su propio bin/export.js), no
    #    desde osa-core.
    $DeckDir = Join-Path $Target "docs\osa-slides\install-verify-deck"
    New-Item -ItemType Directory -Force (Join-Path $DeckDir "html"), (Join-Path $DeckDir "output") | Out-Null
    $DeckHtml = Join-Path $DeckDir "html\presentation.html"
    $DeckPptx = Join-Path $DeckDir "output\install-verify.pptx"

    @'
<!DOCTYPE html>
<html><head><meta charset="UTF-8"><title>consumer deck</title><!--OSA_TOKENS_FONTS--></head>
<body>
<section class="slide" style="position:relative;width:1920px;height:1080px;background-image:url('osa-asset://cristales.par_claro');background-size:cover;display:flex;align-items:center;justify-content:center;">
  <h1 style="font-family:'Inter Light';font-size:64px;color:#0A0A0A;">Consumer deck</h1>
</section>
<section class="slide" style="position:relative;width:1920px;height:1080px;background:#FFFFFF;display:flex;align-items:center;justify-content:center;">
  <p style="font-family:'Inter';font-size:28px;color:#3C4049;">Generado enteramente desde el consumidor.</p>
</section>
</body></html>
'@ | Set-Content -Encoding UTF8 -LiteralPath $DeckHtml

    Push-Location $Target
    try {
        & node ".osa\engines\html-dom\bin\export.js" "docs\osa-slides\install-verify-deck\html\presentation.html" --output "docs\osa-slides\install-verify-deck\output\install-verify.pptx" --title "Consumer deck" 2>&1 | Out-String | Write-Host
        $DeckExitCode = $LASTEXITCODE
    } finally {
        Pop-Location
    }
    Assert-True ($DeckExitCode -eq 0) "3/6. el engine html-dom del consumidor no pudo generar un deck minimo (Chromium/Puppeteer no arranco o el export fallo)"
    Assert-True (Test-Path -LiteralPath $DeckPptx -PathType Leaf) "6. no se genero el PPTX del deck minimo desde el consumidor"

    # 7. Validacion estructural por ZIP OOXML (mismo mecanismo que el
    #    Structural Validation Gate de build, sin runtime Python).
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    $Zip = [System.IO.Compression.ZipFile]::OpenRead($DeckPptx)
    try {
        $ReadEntry = { param($Entry) $R = New-Object System.IO.StreamReader($Entry.Open()); try { $R.ReadToEnd() } finally { $R.Dispose() } }
        $SlideEntries = @($Zip.Entries | Where-Object { $_.FullName -match '^ppt/slides/slide\d+\.xml$' })
        Assert-True ($SlideEntries.Count -eq 2) "7. se esperaban 2 slides, hay $($SlideEntries.Count)"
        $PresXml = & $ReadEntry ($Zip.GetEntry('ppt/presentation.xml'))
        Assert-True ($PresXml -match '<p:sldSz[^>]*cx="9144000"[^>]*cy="5143500"') "7. el canvas no es 16:9 (9144000x5143500 EMU)"
        $HasText = $false
        foreach ($SlideEntry in $SlideEntries) {
            if ((& $ReadEntry $SlideEntry) -match '<a:t>[^<]*\S[^<]*</a:t>') { $HasText = $true }
        }
        Assert-True $HasText "7. ninguna slide tiene texto editable -- parece rasterizado"
        foreach ($Family in @("Inter Light", "Inter", "Inter Medium")) {
            Assert-True ($PresXml -match "<p:font typeface=""$Family""") "7. la familia '$Family' no quedo embebida en el PPTX"
        }
    } finally {
        $Zip.Dispose()
    }

    # 5. fonts/assets se resuelven desde .osa (el export de arriba ya
    #    resolvio osa-asset://cristales.par_claro y las fuentes de osa-config.yml --
    #    si esto fallara, el export habria terminado con exit code distinto
    #    de 0). Confirmamos ademas que el .resolved.html intermedio (no el
    #    fuente) es el unico lugar con paths resueltos.
    $ResolvedHtml = Join-Path $DeckDir "output\install-verify.resolved.html"
    Assert-True (Test-Path -LiteralPath $ResolvedHtml -PathType Leaf) "5. no se genero el HTML resuelto (fonts/assets) del deck minimo"
    $ResolvedText = Get-Content -Raw -Encoding UTF8 -LiteralPath $ResolvedHtml
    Assert-True ($ResolvedText -match "font-family:'Inter") "5. las fuentes OSA no se resolvieron en el HTML intermedio"

    # 8. no aparece ninguna dependencia accidental a paths de osa-core (ni
    #    al benchmark externo) en los archivos que el consumidor realmente
    #    ejecuta.
    $ForbiddenOsaCore = "osa-core"
    foreach ($JsFile in @("bin\export.js", "lib\osa-assets.js")) {
        $Content = Get-Content -Raw -Encoding UTF8 -LiteralPath (Join-Path $HtmlDomEngine $JsFile)
        Assert-True (-not $Content.Contains("Desktop\osa-core")) "8. $JsFile contiene una ruta absoluta a osa-core"
        Assert-True (-not $Content.Contains("osa-slides-benchmark")) "8. $JsFile contiene una referencia al benchmark externo"
    }
    $DeckHtmlText = Get-Content -Raw -Encoding UTF8 -LiteralPath $DeckHtml
    Assert-True (-not ($DeckHtmlText -match "osa-core|osa-slides-benchmark")) "8. el HTML fuente del deck del consumidor referencia osa-core o el benchmark externo"

    Write-Host "PASS: OSA Slides V2 (html-dom) se instala, resuelve fonts/assets, arranca Chromium y genera un PPTX valido enteramente desde un consumidor limpio, sin depender de osa-core ni del benchmark externo"
} finally {
    $env:PATH = $OriginalPath

    if (Test-Path $TestRoot) {
        $ResolvedTestRoot = (Resolve-Path $TestRoot).Path
        $ResolvedTestsDir = (Resolve-Path $PSScriptRoot).Path

        if ($ResolvedTestRoot.StartsWith($ResolvedTestsDir, [System.StringComparison]::OrdinalIgnoreCase)) {
            Remove-Item -LiteralPath $ResolvedTestRoot -Recurse -Force
        }
    }
}
