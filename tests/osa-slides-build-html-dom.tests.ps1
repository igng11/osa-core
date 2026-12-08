param()

$ErrorActionPreference = "Stop"

$OsaCore = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$BuildPolicy = Join-Path $OsaCore "extensions\osa-slides\commands\osa-slides-build.md"
$GeneratePolicy = Join-Path $OsaCore "extensions\osa-slides\commands\osa-slides.md"
$ExportJs = Join-Path $OsaCore "engines\html-dom\bin\export.js"
$PptxEngineDir = Join-Path $OsaCore "engines\pptx"
$TestRoot = Join-Path $PSScriptRoot ".tmp-osa-slides-build-html-dom"

function Assert-True {
    param([bool]$Condition, [string]$Message)
    if (-not $Condition) { throw "FAIL: $Message" }
}

$BuildText = Get-Content -Raw -Encoding UTF8 -LiteralPath $BuildPolicy
$GenerateText = Get-Content -Raw -Encoding UTF8 -LiteralPath $GeneratePolicy

try {
    if (Test-Path $TestRoot) { Remove-Item -LiteralPath $TestRoot -Recurse -Force }
    New-Item -ItemType Directory -Force $TestRoot | Out-Null

    # ------------------------------------------------------------------
    # 1. build reconoce/resuelve html-dom (policy: resolucion + no usar
    #    el clon de benchmark externo + no asumir que corre desde osa-core).
    # ------------------------------------------------------------------
    Assert-True ($BuildText -match "(?i)\.osa/engines/html-dom/bin/export\.js") "build no resuelve .osa/engines/html-dom/bin/export.js"
    Assert-True ($BuildText -match "(?i)no asumir que el build corre desde .osa-core.") "build no aclara que no debe asumir que corre desde osa-core"
    Assert-True ($BuildText -match "(?is)nunca una.{0,5}fuente v.lida en producci.n") "build no descarta explicitamente el clon de benchmark externo como fuente valida"
    Assert-True ($BuildText -match "(?i)html-dom.{0,20}\(default, preferred\)|html-dom.{0,10}\(default") "build no declara html-dom como el engine por defecto"

    # ------------------------------------------------------------------
    # 2 & 3 & 4. genera HTML intermedio + PPTX valido + sin paths
    #    hardcodeados -- prueba funcional real, mismo mecanismo que build
    #    debe invocar (engines/html-dom/bin/export.js), con un fixture
    #    minimo de 2 slides que usa osa-asset:// como lo exige la policy.
    # ------------------------------------------------------------------
    Assert-True (Test-Path -LiteralPath $ExportJs -PathType Leaf) "engines/html-dom/bin/export.js no existe -- no se puede probar el mecanismo real"

    $HtmlDir = Join-Path $TestRoot "html"
    New-Item -ItemType Directory -Force $HtmlDir | Out-Null
    $FixtureHtml = Join-Path $HtmlDir "fixture.html"
    $OutputPptx = Join-Path $TestRoot "output\fixture.pptx"

    @'
<!DOCTYPE html>
<html><head><meta charset="UTF-8"><title>fixture minimo</title></head>
<body>
<section class="slide" style="position:relative;width:1920px;height:1080px;background-image:url('osa-asset://cristales.par_claro');background-size:cover;display:flex;align-items:center;justify-content:center;">
  <h1 style="font-family:sans-serif;font-size:48px;color:#0A0A0A;">Slide de prueba minima</h1>
</section>
<section class="slide" style="position:relative;width:1920px;height:1080px;background:#FFFFFF;display:flex;align-items:center;justify-content:center;">
  <p style="font-family:sans-serif;font-size:32px;color:#15171C;">Segunda slide, sin imagen de fondo.</p>
</section>
</body></html>
'@ | Set-Content -Encoding UTF8 -LiteralPath $FixtureHtml

    & node $ExportJs $FixtureHtml --output $OutputPptx --title "Fixture minimo" 2>&1 | Out-String | Write-Host
    Assert-True ($LASTEXITCODE -eq 0) "engines/html-dom/bin/export.js fallo al exportar el fixture minimo"
    Assert-True (Test-Path -LiteralPath $OutputPptx -PathType Leaf) "no se genero el PPTX del fixture minimo"

    # 4. El HTML *fuente* (el que build debe guardar en html/) no debe tener
    #    ningun path hardcodeado -- el propio fixture ya lo cumple por
    #    construccion (solo usa osa-asset://); lo verificamos igual.
    $FixtureHtmlText = Get-Content -Raw -Encoding UTF8 -LiteralPath $FixtureHtml
    Assert-True (-not ($FixtureHtmlText -match "file:///")) "el HTML fuente no deberia contener ningun file:/// hardcodeado"
    Assert-True (-not ($FixtureHtmlText -match "data:image")) "el HTML fuente no deberia contener ningun data-URI armado a mano"
    Assert-True ($FixtureHtmlText -match "osa-asset://") "el HTML fuente deberia usar referencias semanticas osa-asset://"

    # 3. PPTX valido, reabierto como ZIP OOXML (mismo mecanismo que el
    #    Structural Validation Gate de build: PowerShell + System.IO.Compression,
    #    sin runtime Python): 2 slides, 16:9 nativo de html-dom, con texto
    #    editable, forma nativa y fuentes embebidas.
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    $Zip = [System.IO.Compression.ZipFile]::OpenRead($OutputPptx)
    try {
        $ReadEntry = { param($Entry) $R = New-Object System.IO.StreamReader($Entry.Open()); try { $R.ReadToEnd() } finally { $R.Dispose() } }
        $SlideEntries = @($Zip.Entries | Where-Object { $_.FullName -match '^ppt/slides/slide\d+\.xml$' })
        Assert-True ($SlideEntries.Count -eq 2) "se esperaban 2 slides en el PPTX, hay $($SlideEntries.Count)"
        $PresEntry = $Zip.GetEntry('ppt/presentation.xml')
        Assert-True ($null -ne $PresEntry) "el PPTX no tiene ppt/presentation.xml"
        $PresXml = & $ReadEntry $PresEntry
        Assert-True ($PresXml -match '<p:sldSz[^>]*cx="9144000"[^>]*cy="5143500"') "el canvas no es 16:9 (9144000x5143500 EMU)"
        foreach ($SlideEntry in $SlideEntries) {
            $SlideXml = & $ReadEntry $SlideEntry
            Assert-True ($SlideXml -match '<a:t>[^<]*\S[^<]*</a:t>') "$($SlideEntry.FullName) no tiene texto editable -- parece rasterizada"
            Assert-True ($SlideXml -match '<p:sp>') "$($SlideEntry.FullName) no tiene ninguna forma nativa"
        }
        foreach ($Family in @("Inter Light", "Inter", "Inter Medium")) {
            Assert-True ($PresXml -match "<p:font typeface=""$Family""") "la familia '$Family' no quedo embebida en el PPTX"
        }
        Assert-True (@($Zip.Entries | Where-Object { $_.FullName -match '^ppt/media/.+' }).Count -ge 1) "el asset osa-asset:// no se inserto en ppt/media"
    } finally {
        $Zip.Dispose()
    }

    # ------------------------------------------------------------------
    # 5. html-dom es el unico engine: engines/pptx fue eliminado y build no
    #    ofrece fallback a otra via.
    # ------------------------------------------------------------------
    Assert-True (-not (Test-Path -LiteralPath (Join-Path $PptxEngineDir "engine.py"))) "engines/pptx fue eliminado y no deberia existir"
    Assert-True (-not ($BuildText -match "(?i)engines/pptx|slide-plan\.yml|python-pptx")) "build todavia menciona el engine pptx eliminado, slide-plan.yml o python-pptx"
    Assert-True ($BuildText -match "(?is)nunca se reintenta silenciosamente") "build no prohibe explicitamente reintentar por otra via ante un error de html-dom"
    Assert-True ($BuildText -match "(?i)System\.IO\.Compression") "build no documenta la validacion estructural por ZIP/PowerShell"

    # ------------------------------------------------------------------
    # 6. una spec V1 simple sigue siendo consumible (compatibilidad).
    # ------------------------------------------------------------------
    Assert-True ($BuildText -match "(?is)Compatibilidad con specs V1") "build no tiene una seccion de compatibilidad con specs V1"
    Assert-True ($BuildText -match "(?is)son pistas sem.nticas, nunca una.{0,5}limitaci.n del renderer") "build no aclara que las composiciones V1 son pistas, no una limitacion, en el path html-dom"
    Assert-True ($BuildText -match "(?is)Una spec V1\s+simple.{0,60}sigue siendo.{0,20}perfectamente consumible") "build no confirma que una spec V1 simple sigue siendo consumible"

    Write-Host "PASS: osa-slides-build.md resuelve html-dom, genera HTML+PPTX validos sin paths hardcodeados, valida el PPTX por ZIP, no depende del engine pptx eliminado y sigue aceptando specs V1"
} finally {
    if (Test-Path $TestRoot) {
        Remove-Item -LiteralPath $TestRoot -Recurse -Force
    }
}
