param()

$ErrorActionPreference = "Stop"

$OsaCore = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$Installer = Join-Path $OsaCore "install-osa.ps1"
$TestRoot = Join-Path $PSScriptRoot ".tmp-osa-email-install"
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

    # 1. Instalacion portable de los tres sistemas (osa-doc, osa-slides,
    #    osa-email) para Codex, con -Integration por default.
    & $Installer -TargetProject $Target

    $DocxEngine = Join-Path $Target ".osa\engines\docx"
    $DocxPython = Join-Path $DocxEngine ".venv\Scripts\python.exe"
    $PptxEngine = Join-Path $Target ".osa\engines\pptx"
    $DocExtension = Join-Path $Target ".osa\extensions\osa-doc"
    $SlidesExtension = Join-Path $Target ".osa\extensions\osa-slides"
    $EmailExtension = Join-Path $Target ".osa\extensions\osa-email"
    $EmailEngineRoot = Join-Path $Target ".osa\engines\email"

    # 2. osa-doc permanece intacto: engine byte-identico a la fuente, no
    #    modificado al agregar osa-email al instalador. osa-slides ya no tiene
    #    engine Python (engines/pptx se elimino; usa html-dom): no se instala
    #    .osa/engines/pptx.
    foreach ($EngineFile in @("engine.py", "components.py", "plan_builder.py", "builder.py")) {
        $Installed = Join-Path $DocxEngine $EngineFile
        $Source = Join-Path $OsaCore "engines\docx\$EngineFile"
        Assert-True (Test-Path -LiteralPath $Installed -PathType Leaf) "osa-doc: falta $EngineFile"
        Assert-True (
            (Get-FileHash -LiteralPath $Installed).Hash -eq (Get-FileHash -LiteralPath $Source).Hash
        ) "osa-doc: $EngineFile fue modificado al agregar osa-email"
    }
    Assert-True (Test-Path -LiteralPath $DocxPython -PathType Leaf) "osa-doc: no se creo su runtime .venv"

    Assert-True (-not (Test-Path -LiteralPath $PptxEngine)) "osa-slides: se instalo .osa/engines/pptx, que ya no existe"

    # 3. osa-email queda registrado como extension portable (comandos +
    #    template), sin engine/.venv propio: no debe existir
    #    .osa/engines/email en absoluto.
    Assert-True (Test-Path -LiteralPath (Join-Path $EmailExtension "extension.yml") -PathType Leaf) "osa-email: no se instalo la extension"
    Assert-True (Test-Path -LiteralPath (Join-Path $EmailExtension "commands\osa-email.md") -PathType Leaf) "osa-email: no se instalo el comando generate"
    Assert-True (Test-Path -LiteralPath (Join-Path $EmailExtension "commands\osa-email-build.md") -PathType Leaf) "osa-email: no se instalo el comando build"
    Assert-True (Test-Path -LiteralPath (Join-Path $EmailExtension "commands\osa-email-direct.md") -PathType Leaf) "osa-email: no se instalo el comando direct"
    Assert-True (Test-Path -LiteralPath (Join-Path $EmailExtension "templates\osa-email-template.md") -PathType Leaf) "osa-email: no se instalo el template"
    Assert-True (-not (Test-Path -LiteralPath $EmailEngineRoot)) "osa-email: se creo un engine/.venv propio, y no deberia tener uno"

    # 4. design-system/email/ (biblioteca de componentes heredada) ya no
    #    existe: la identidad de email viene del paquete OSA RevOps, que se
    #    instala en design-system/osa-revops/ junto con osa-config.yml.
    $DesignSystemTarget = Join-Path $Target "design-system"
    Assert-True (-not (Test-Path -LiteralPath (Join-Path $DesignSystemTarget "email"))) "se instalo design-system/email/, que ya no existe"
    Assert-True (Test-Path -LiteralPath (Join-Path $DesignSystemTarget "osa-config.yml") -PathType Leaf) "no se instalo design-system/osa-config.yml"
    foreach ($EmailIdentityFile in @(
        "osa-revops\01_Sistema.md",
        "osa-revops\15_Mailing.md",
        "osa-revops\17_Publicacion_email.md",
        "osa-revops\12_Firmas_email.md",
        "osa-revops\18_Cristales.md",
        "osa-revops\components\Newsletter\preview.html",
        "osa-revops\assets\Logo\osa-sello-navy-340.png",
        "osa-revops\assets\Email\chip-celeste-check.png",
        "osa-revops\assets\Email\chip-blanco-check.png"
    )) {
        Assert-True (Test-Path -LiteralPath (Join-Path $DesignSystemTarget $EmailIdentityFile) -PathType Leaf) "osa-email: no se instalo design-system/$EmailIdentityFile"
    }

    # 5. -Integration sigue soportando codex y claude, y osa-email se
    #    instala en ambos casos.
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
    Assert-True (Test-Path -LiteralPath (Join-Path $ClaudeTarget ".osa\extensions\osa-email\extension.yml") -PathType Leaf) "osa-email no se instalo con -Integration claude"
    Assert-True (Test-Path -LiteralPath (Join-Path $ClaudeTarget ".osa\extensions\osa-slides\extension.yml") -PathType Leaf) "osa-slides no se instalo con -Integration claude"
    Assert-True (Test-Path -LiteralPath (Join-Path $ClaudeTarget ".osa\extensions\osa-doc\extension.yml") -PathType Leaf) "osa-doc no se instalo con -Integration claude"

    # 6. Segunda instalacion sobre el mismo target: idempotente. No recrea
    #    el venv existente de osa-doc, y no falla ni crea un
    #    engine para osa-email (que no lo tiene).
    $DocxPythonTimestamp = (Get-Item -LiteralPath $DocxPython).LastWriteTimeUtc
    & $Installer -TargetProject $Target
    Assert-True ((Get-Item -LiteralPath $DocxPython).LastWriteTimeUtc -eq $DocxPythonTimestamp) "la segunda instalacion recreo innecesariamente el venv de osa-doc"
    Assert-True (-not (Test-Path -LiteralPath $EmailEngineRoot)) "la segunda instalacion creo un engine/.venv para osa-email"
    Assert-True (Test-Path -LiteralPath (Join-Path $EmailExtension "extension.yml") -PathType Leaf) "la segunda instalacion perdio la extension osa-email"

    Write-Host "PASS: osa-email se instala portablemente (sin engine propio) junto a osa-doc (intacto) y osa-slides, con identidad desde design-system/osa-revops, con -Integration codex/claude e idempotencia"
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
