param()

$ErrorActionPreference = "Stop"

$OsaCore = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$Installer = Join-Path $OsaCore "install-osa.ps1"
$BuildPolicy = Join-Path $OsaCore "extensions\osa-doc\commands\osa-doc-build.md"
$TestRoot = Join-Path $PSScriptRoot ".tmp-install-osa"
$Target = Join-Path $TestRoot "consumer"
$FakeBin = Join-Path $TestRoot "bin"
$SpecifyLog = Join-Path $TestRoot "specify.log"
$OriginalPath = $env:PATH

function Assert-True {
    param(
        [bool]$Condition,
        [string]$Message
    )

    if (-not $Condition) {
        throw "FAIL: $Message"
    }
}

try {
    if (Test-Path $TestRoot) {
        Remove-Item -LiteralPath $TestRoot -Recurse -Force
    }

    New-Item -ItemType Directory -Force $Target, $FakeBin | Out-Null

    "@echo off`r`necho %*>>`"$SpecifyLog`"`r`nif `"%1 %2`"==`"init --here`" mkdir .specify`r`nexit /b 0" |
        Set-Content -Encoding Ascii (Join-Path $FakeBin "specify.cmd")

    $env:PATH = "$FakeBin;$OriginalPath"

    & $Installer -TargetProject $Target

    $Engine = Join-Path $Target ".osa\engines\docx"
    $Python = Join-Path $Engine ".venv\Scripts\python.exe"

    Assert-True (Test-Path (Join-Path $Target "design-system\osa-config.yml") -PathType Leaf) "no se instalo osa-config.yml"
    Assert-True (Test-Path (Join-Path $Target "design-system\osa-revops\01_Sistema.md") -PathType Leaf) "no se instalo el paquete OSA RevOps"
    Assert-True (Test-Path (Join-Path $Target "design-system\osa-revops\tokens.json") -PathType Leaf) "no se instalaron los tokens del paquete"
    Assert-True (Test-Path (Join-Path $Target "design-system\osa-revops\assets\Logo\osa-sello-navy-340.png") -PathType Leaf) "no se instalaron los assets del paquete"
    Assert-True (Test-Path (Join-Path $Target "design-system\fonts\inter\Inter-Regular.ttf") -PathType Leaf) "no se instalaron las fuentes TTF"
    Assert-True (-not (Test-Path (Join-Path $Target "design-system\osa-revops\exports"))) "se copiaron los exports del paquete"
    Assert-True (-not (Test-Path (Join-Path $Target "design-system\osa-revops\assets\Muestras"))) "se copiaron las muestras del paquete"
    Assert-True (-not (Test-Path (Join-Path $Target "design-system\spec-osa.md"))) "se instalo spec-osa.md (ya no existe)"
    Assert-True (Test-Path (Join-Path $Target ".osa\preset\preset.yml") -PathType Leaf) "no se instalo el preset local"
    Assert-True (Test-Path (Join-Path $Target ".osa\extensions\osa-doc\extension.yml") -PathType Leaf) "no se instalo la extension local"
    Assert-True (Test-Path (Join-Path $Target ".osa\extensions\osa-doc\commands\osa-doc.md") -PathType Leaf) "falta el comando generate"
    Assert-True (Test-Path (Join-Path $Target ".osa\extensions\osa-doc\commands\osa-doc-build.md") -PathType Leaf) "falta el comando build"
    Assert-True (Test-Path $Engine -PathType Container) "el engine no fue instalado"

    foreach ($RequiredFile in @("engine.py", "components.py", "plan_builder.py")) {
        Assert-True (Test-Path (Join-Path $Engine $RequiredFile) -PathType Leaf) "falta $RequiredFile"
    }

    foreach ($ExcludedPath in @(
        "build_docx.reference.py",
        "osa-docx-a4-portrait-3-pages.docx",
        "propuesta-comercial-osa-partner-template.docx",
        "__pycache__"
    )) {
        Assert-True (-not (Test-Path (Join-Path $Engine $ExcludedPath))) "se copio el artefacto excluido $ExcludedPath"
    }

    Assert-True (Test-Path $Python -PathType Leaf) "no se creo .venv\Scripts\python.exe"
    Push-Location $Engine
    try {
        & $Python -c "import yaml, docx, PIL; import engine, components, plan_builder"
    } finally {
        Pop-Location
    }
    Assert-True ($LASTEXITCODE -eq 0) "el entorno virtual no puede importar el engine y sus dependencias"

    $PythonTimestamp = (Get-Item $Python).LastWriteTimeUtc
    Set-Content -Encoding Utf8 (Join-Path $Engine "engine.py") "# engine desactualizado"
    & $Installer -TargetProject $Target
    Assert-True ((Get-Item $Python).LastWriteTimeUtc -eq $PythonTimestamp) "la segunda instalacion recreo innecesariamente el entorno virtual"
    Assert-True (
        (Get-FileHash (Join-Path $Engine "engine.py")).Hash -eq
        (Get-FileHash (Join-Path $OsaCore "engines\docx\engine.py")).Hash
    ) "la segunda instalacion no actualizo el engine"

    $Policy = Get-Content -Raw $BuildPolicy
    Assert-True ($Policy.Contains('.osa/engines/docx/')) "la policy no prioriza el engine instalado"
    Assert-True ($Policy.Contains('.osa/engines/docx/.venv/Scripts/python.exe')) "la policy no usa el Python local"
    Assert-True ($Policy.Contains('no buscar, seleccionar, crear ni ejecutar builders específicos')) "la policy permite builders por documento"
    Assert-True (Test-Path (Join-Path $Target ".osa\engines\docx\plan_builder.py")) "la ruta resuelta por la policy no existe"

    $SpecifyCalls = Get-Content -Raw $SpecifyLog
    Assert-True ($SpecifyCalls.Contains("preset add --dev $Target\.osa\preset")) "el preset no se registro desde el proyecto consumidor"
    Assert-True ($SpecifyCalls.Contains("extension add --dev $Target\.osa\extensions\osa-doc")) "la extension no se registro desde el proyecto consumidor"
    $LegacyCheckoutName = "spec-kit" + "-test"
    Assert-True (-not $SpecifyCalls.Contains($LegacyCheckoutName)) "Spec Kit recibio una ruta hacia el checkout historico"

    Write-Host "PASS: instalacion completa, venv, idempotencia y resolucion de build policy"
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
