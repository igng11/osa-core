param()

$ErrorActionPreference = "Stop"

$OsaCore = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$Installer = Join-Path $OsaCore "install-osa.ps1"
$TestRoot = Join-Path $PSScriptRoot ".tmp-osa-slides-install"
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

    # specify.cmd real-para-git, falso-para-Spec-Kit: crea .specify en el
    # primer init (como haria Spec Kit real) y registra cada invocacion,
    # incluida la integracion pedida, sin depender de la red.
    @"
@echo off
echo %*>>"$SpecifyLog"
if "%1 %2"=="init --here" mkdir ".specify" 2>nul
exit /b 0
"@ | Set-Content -Encoding Ascii (Join-Path $FakeBin "specify.cmd")

    $env:PATH = "$FakeBin;$OriginalPath"

    # 1. Instalacion portable de ambos sistemas (engine + extension) para
    #    Codex, con -Integration por default.
    & $Installer -TargetProject $Target

    $DocxEngine = Join-Path $Target ".osa\engines\docx"
    $DocxPython = Join-Path $DocxEngine ".venv\Scripts\python.exe"
    $PptxEngine = Join-Path $Target ".osa\engines\pptx"
    $HtmlDomEngine = Join-Path $Target ".osa\engines\html-dom"
    $HtmlDomNodeModules = Join-Path $HtmlDomEngine "node_modules"
    $HtmlDomExport = Join-Path $HtmlDomEngine "bin\export.js"
    $DocExtension = Join-Path $Target ".osa\extensions\osa-doc"
    $SlidesExtension = Join-Path $Target ".osa\extensions\osa-slides"
    $SlidesDesignSystem = Join-Path $Target "design-system\slides"

    # 2. osa-doc sigue instalado e intacto: sus archivos existen y son
    #    byte-identicos a la fuente (no se modificaron al generalizar el
    #    instalador para soportar dos sistemas).
    foreach ($EngineFile in @("engine.py", "components.py", "plan_builder.py", "builder.py")) {
        $Installed = Join-Path $DocxEngine $EngineFile
        $Source = Join-Path $OsaCore "engines\docx\$EngineFile"
        Assert-True (Test-Path -LiteralPath $Installed -PathType Leaf) "osa-doc: falta $EngineFile"
        Assert-True (
            (Get-FileHash -LiteralPath $Installed).Hash -eq (Get-FileHash -LiteralPath $Source).Hash
        ) "osa-doc: $EngineFile fue modificado por el instalador generalizado"
    }
    Assert-True (Test-Path -LiteralPath (Join-Path $DocExtension "extension.yml") -PathType Leaf) "osa-doc: no se instalo la extension"
    Assert-True (Test-Path -LiteralPath $DocxPython -PathType Leaf) "osa-doc: no se creo su runtime .venv"

    # 3. La extension osa-slides se instala junto a osa-doc. Su unico engine
    #    es html-dom (Node): el engine pptx (Python) fue eliminado y no se
    #    instala ni deja un runtime .venv.
    Assert-True (Test-Path -LiteralPath (Join-Path $SlidesExtension "extension.yml") -PathType Leaf) "osa-slides: no se instalo la extension"
    Assert-True (-not (Test-Path -LiteralPath $PptxEngine)) "osa-slides: no deberia instalarse .osa/engines/pptx (engine eliminado)"

    $ForbiddenRoot = "C:\Users"

    # 3b. runtime Node reconocido e instalado: el engine de OSA Slides
    #     (html-dom) se copia completo y sus dependencias Node quedan
    #     instaladas localmente en el consumidor (no en osa-core).
    foreach ($HtmlDomFile in @("package.json", "pnpm-lock.yaml", "PATCHES.md", "bin\export.js", "lib\osa-assets.js")) {
        $Installed = Join-Path $HtmlDomEngine $HtmlDomFile
        $Source = Join-Path $OsaCore "engines\html-dom\$HtmlDomFile"
        Assert-True (Test-Path -LiteralPath $Installed -PathType Leaf) "osa-slides (html-dom): falta $HtmlDomFile"
        Assert-True (
            (Get-FileHash -LiteralPath $Installed).Hash -eq (Get-FileHash -LiteralPath $Source).Hash
        ) "osa-slides (html-dom): $HtmlDomFile fue modificado al instalar"
    }
    Assert-True (Test-Path -LiteralPath (Join-Path $HtmlDomEngine "vendor\dom-to-pptx-osa\dist\dom-to-pptx-node.mjs") -PathType Leaf) "osa-slides (html-dom): no se copio el build vendorizado dom-to-pptx-node.mjs"
    Assert-True (Test-Path -LiteralPath $HtmlDomNodeModules -PathType Container) "osa-slides (html-dom): no se instalaron las dependencias Node locales (node_modules)"
    Assert-True (Test-Path -LiteralPath (Join-Path $HtmlDomNodeModules "puppeteer") -PathType Container) "osa-slides (html-dom): falta la dependencia puppeteer instalada"
    Assert-True (-not (Test-Path -LiteralPath (Join-Path $HtmlDomEngine ".install-verify"))) "osa-slides (html-dom): quedo un directorio de verificacion temporal sin limpiar"

    foreach ($JsFile in @("bin\export.js", "lib\osa-assets.js")) {
        $Content = Get-Content -Raw -LiteralPath (Join-Path $HtmlDomEngine $JsFile)
        Assert-True (-not $Content.Contains($ForbiddenRoot)) "$JsFile contiene una ruta absoluta de esta PC"
    }

    # 3c. html-dom es el engine de osa-slides.
    Assert-True (Test-Path -LiteralPath $HtmlDomExport -PathType Leaf) "html-dom no quedo instalado"

    # 3d. design-system/slides (guia de mecanismo + Visual Quality Gate) y la
    #     identidad OSA RevOps se propagan al consumidor, en la ubicacion que
    #     generate/build esperan. tokens.css y primitives de slides fueron
    #     eliminados: los valores viven en osa-revops/tokens.css.
    Assert-True (Test-Path -LiteralPath (Join-Path $SlidesDesignSystem "SLIDES-GUIDE.md") -PathType Leaf) "no se propago design-system/slides/SLIDES-GUIDE.md"
    Assert-True (Test-Path -LiteralPath (Join-Path $SlidesDesignSystem "tools\visual-quality-check.mjs") -PathType Leaf) "no se propago design-system/slides/tools/visual-quality-check.mjs"
    Assert-True (-not (Test-Path -LiteralPath (Join-Path $SlidesDesignSystem "tokens.css"))) "design-system/slides/tokens.css fue eliminado y no deberia propagarse"
    Assert-True (-not (Test-Path -LiteralPath (Join-Path $SlidesDesignSystem "primitives"))) "design-system/slides/primitives fue eliminado y no deberia propagarse"
    Assert-True (Test-Path -LiteralPath (Join-Path $Target "design-system\osa-config.yml") -PathType Leaf) "no se propago design-system/osa-config.yml"
    Assert-True (Test-Path -LiteralPath (Join-Path $Target "design-system\osa-revops\01_Sistema.md") -PathType Leaf) "no se propago el paquete design-system/osa-revops"

    # 4. -Integration sigue soportando codex y claude tras generalizar el
    #    instalador a multiples engines/extensiones.
    $InitCalls = @(@(Get-Content -LiteralPath $SpecifyLog) | Where-Object { $_ -match "^init --here" })
    Assert-True ($InitCalls.Count -eq 1) "se inicializo Spec Kit mas de una vez"
    Assert-True ($InitCalls[0] -match "--integration codex ") "el default sin -Integration no fue codex"

    Remove-Item -LiteralPath $SpecifyLog -Force
    $ClaudeTarget = Join-Path $TestRoot "consumer-claude"
    New-Item -ItemType Directory -Force $ClaudeTarget | Out-Null
    & $Installer -TargetProject $ClaudeTarget -Integration claude

    $ClaudeInitCalls = @(@(Get-Content -LiteralPath $SpecifyLog) | Where-Object { $_ -match "^init --here" })
    Assert-True ($ClaudeInitCalls.Count -eq 1) "se inicializo Spec Kit mas de una vez para claude"
    Assert-True ($ClaudeInitCalls[0] -match "--integration claude ") "-Integration claude no se propago a Spec Kit"
    Assert-True (Test-Path -LiteralPath (Join-Path $ClaudeTarget ".osa\extensions\osa-slides\extension.yml") -PathType Leaf) "osa-slides no se instalo con -Integration claude"
    Assert-True (Test-Path -LiteralPath (Join-Path $ClaudeTarget ".osa\extensions\osa-doc\extension.yml") -PathType Leaf) "osa-doc no se instalo con -Integration claude"

    # 5. Segunda instalacion sobre el mismo target: idempotente, no recrea
    #    los venv ya existentes, y el runtime Node de html-dom sigue
    #    funcionando (sin necesidad de una reinstalacion completa) --
    #    "razonablemente idempotente": pnpm/la verificacion pueden volver a
    #    correr, pero no deberian romper ni recrear desde cero lo que ya
    #    esta bien instalado.
    $DocxPythonTimestamp = (Get-Item -LiteralPath $DocxPython).LastWriteTimeUtc
    $HtmlDomExportHashBefore = (Get-FileHash -LiteralPath $HtmlDomExport).Hash
    & $Installer -TargetProject $Target
    Assert-True ((Get-Item -LiteralPath $DocxPython).LastWriteTimeUtc -eq $DocxPythonTimestamp) "la segunda instalacion recreo innecesariamente el venv de osa-doc"
    Assert-True (-not (Test-Path -LiteralPath $PptxEngine)) "la segunda instalacion creo .osa/engines/pptx"
    Assert-True (Test-Path -LiteralPath $HtmlDomExport -PathType Leaf) "la segunda instalacion de html-dom no dejo el engine en un estado usable"
    Assert-True ((Get-FileHash -LiteralPath $HtmlDomExport).Hash -eq $HtmlDomExportHashBefore) "la segunda instalacion modifico bin/export.js de html-dom"
    Assert-True (Test-Path -LiteralPath $HtmlDomNodeModules -PathType Container) "la segunda instalacion de html-dom perdio node_modules"
    Assert-True (-not (Test-Path -LiteralPath (Join-Path $HtmlDomEngine ".install-verify"))) "la segunda instalacion de html-dom dejo un directorio de verificacion temporal sin limpiar"

    Write-Host "PASS: osa-slides se instala portablemente junto a osa-doc (intacto), con html-dom como unico engine (sin engine pptx) + design-system/slides y osa-revops propagados, -Integration codex/claude e idempotencia"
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
