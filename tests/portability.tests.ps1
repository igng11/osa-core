param()

$ErrorActionPreference = "Stop"

$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$TestRoot = Join-Path $PSScriptRoot ".tmp-portability"
$PortableRepo = Join-Path $TestRoot "portable-checkout"
$EmptyTarget = Join-Path $TestRoot "empty-consumer"
$InitializedTarget = Join-Path $TestRoot "initialized-consumer"
$FakeBin = Join-Path $TestRoot "bin"
$SpecifyLog = Join-Path $TestRoot "specify.log"
$OriginalPath = $env:PATH

function Assert-True {
    param([bool]$Condition, [string]$Message)
    if (-not $Condition) { throw "FAIL: $Message" }
}

function Assert-OsaInstallation {
    param([string]$Target)

    $DesignSystem = Join-Path $Target "design-system"
    $Preset = Join-Path $Target ".osa\preset"
    $Extension = Join-Path $Target ".osa\extensions\osa-doc"
    $Engine = Join-Path $Target ".osa\engines\docx"
    $Python = Join-Path $Engine ".venv\Scripts\python.exe"

    foreach ($RequiredPath in @(
        (Join-Path $Target ".specify"),
        (Join-Path $DesignSystem "osa-config.yml"),
        (Join-Path $DesignSystem "osa-revops\01_Sistema.md"),
        (Join-Path $DesignSystem "osa-revops\14_Documentos_A4.md"),
        (Join-Path $DesignSystem "osa-revops\tokens.json"),
        (Join-Path $DesignSystem "osa-revops\assets\Logo\osa-sello-navy-340.png"),
        (Join-Path $DesignSystem "fonts\inter\Inter-Light.ttf"),
        (Join-Path $DesignSystem "fonts\inter\Inter-Regular.ttf"),
        (Join-Path $DesignSystem "fonts\inter\Inter-Medium.ttf"),
        (Join-Path $Preset "preset.yml"),
        (Join-Path $Preset "templates\spec-template.md"),
        (Join-Path $Extension "extension.yml"),
        (Join-Path $Extension "commands\osa-doc.md"),
        (Join-Path $Extension "commands\osa-doc-build.md"),
        (Join-Path $Engine "engine.py"),
        (Join-Path $Engine "components.py"),
        (Join-Path $Engine "plan_builder.py"),
        (Join-Path $Engine "builder.py"),
        $Python
    )) {
        Assert-True (Test-Path -LiteralPath $RequiredPath) "falta $RequiredPath"
    }

    # Layout OSA RevOps: sin restos de la identidad anterior ni material de muestra.
    foreach ($ExcludedPath in @(
        (Join-Path $DesignSystem "spec-osa.md"),
        (Join-Path $DesignSystem "assets"),
        (Join-Path $DesignSystem "email"),
        (Join-Path $DesignSystem "osa-revops\exports"),
        (Join-Path $DesignSystem "osa-revops\assets\Muestras"),
        (Join-Path $Target ".osa\engines\pptx")
    )) {
        Assert-True (-not (Test-Path -LiteralPath $ExcludedPath)) "no deberia instalarse $ExcludedPath"
    }

    Push-Location $Engine
    try {
        & $Python -c "import yaml, docx, PIL; import engine, components, plan_builder, builder"
    } finally {
        Pop-Location
    }
    Assert-True ($LASTEXITCODE -eq 0) "fallaron los imports Python en $Target"
}

try {
    if (Test-Path -LiteralPath $TestRoot) {
        Remove-Item -LiteralPath $TestRoot -Recurse -Force
    }

    New-Item -ItemType Directory -Force $PortableRepo, $EmptyTarget, $InitializedTarget, $FakeBin | Out-Null

    foreach ($Directory in @("design-system", "preset", "extensions", "engines")) {
        Copy-Item -LiteralPath (Join-Path $RepoRoot $Directory) -Destination $PortableRepo -Recurse
    }
    Copy-Item -LiteralPath (Join-Path $RepoRoot "install-osa.ps1") -Destination $PortableRepo

    @"
@echo off
echo %CD%^|%*>>"$SpecifyLog"
if "%1 %2"=="init --here" mkdir ".specify" 2>nul
exit /b 0
"@ | Set-Content -Encoding Ascii (Join-Path $FakeBin "specify.cmd")
    $env:PATH = "$FakeBin;$OriginalPath"

    $Installer = Join-Path $PortableRepo "install-osa.ps1"

    # 1. Target completamente vacio: debe inicializar Spec Kit automaticamente.
    & $Installer -TargetProject $EmptyTarget
    Assert-OsaInstallation -Target $EmptyTarget
    $EmptyPython = Join-Path $EmptyTarget ".osa\engines\docx\.venv\Scripts\python.exe"
    $EmptyPythonTimestamp = (Get-Item -LiteralPath $EmptyPython).LastWriteTimeUtc

    # 3. Segunda ejecucion: no reinicializa Spec Kit ni recrea el runtime.
    & $Installer -TargetProject $EmptyTarget
    Assert-OsaInstallation -Target $EmptyTarget
    Assert-True ((Get-Item -LiteralPath $EmptyPython).LastWriteTimeUtc -eq $EmptyPythonTimestamp) "la segunda ejecucion recreo el runtime"

    # 2. Target ya inicializado: el marcador permite comprobar que no fue reinicializado.
    $InitializedSpecify = Join-Path $InitializedTarget ".specify"
    New-Item -ItemType Directory -Force $InitializedSpecify | Out-Null
    $ExistingMarker = Join-Path $InitializedSpecify "existing.marker"
    Set-Content -LiteralPath $ExistingMarker -Value "preserve"
    & $Installer -TargetProject $InitializedTarget
    Assert-OsaInstallation -Target $InitializedTarget
    Assert-True (Test-Path -LiteralPath $ExistingMarker -PathType Leaf) "se reinicializo el target que ya tenia Spec Kit"

    $SpecifyCalls = @(Get-Content -LiteralPath $SpecifyLog)
    $InitCalls = @($SpecifyCalls | Where-Object { $_ -match "\|init --here " })
    Assert-True ($InitCalls.Count -eq 1) "Spec Kit debia inicializarse exactamente una vez y se invoco $($InitCalls.Count) veces"
    Assert-True ($InitCalls[0].StartsWith("$EmptyTarget|", [System.StringComparison]::OrdinalIgnoreCase)) "Spec Kit se inicializo en un target incorrecto"
    Assert-True ($InitCalls[0].Contains("init --here --integration codex --script ps --ignore-agent-tools --non-interactive --force")) "faltan argumentos automaticos de inicializacion"

    foreach ($Target in @($EmptyTarget, $InitializedTarget)) {
        $Preset = Join-Path $Target ".osa\preset"
        $Extension = Join-Path $Target ".osa\extensions\osa-doc"
        $CallsForTarget = $SpecifyCalls -join [Environment]::NewLine
        Assert-True ($CallsForTarget.Contains("preset add --dev $Preset")) "el preset no se registro desde $Target"
        Assert-True ($CallsForTarget.Contains("extension add --dev $Extension")) "la extension no se registro desde $Target"
    }

    $Forbidden = "spec-kit" + "-test"
    $TextFiles = Get-ChildItem -LiteralPath $EmptyTarget, $InitializedTarget -File -Recurse | Where-Object {
        $_.Extension -in @(".md", ".yml", ".yaml", ".py", ".ps1", ".json", ".toml", ".txt")
    }
    foreach ($TextFile in $TextFiles) {
        $Content = [string](Get-Content -Raw -LiteralPath $TextFile.FullName)
        if ($null -eq $Content) { $Content = "" }
        Assert-True (-not $Content.Contains($Forbidden)) "dependencia historica en $($TextFile.FullName)"
    }

    $AllCalls = $SpecifyCalls -join [Environment]::NewLine
    Assert-True (-not $AllCalls.Contains($PortableRepo)) "la registracion depende del checkout portable"
    Assert-True (-not $AllCalls.Contains($Forbidden)) "la registracion conserva el nombre del checkout historico"

    Write-Host "PASS: target vacio, target con Spec Kit y segunda ejecucion idempotente"
} finally {
    $env:PATH = $OriginalPath
    if (Test-Path -LiteralPath $TestRoot) {
        $ResolvedTestRoot = (Resolve-Path -LiteralPath $TestRoot).Path
        $ResolvedTestsDir = (Resolve-Path -LiteralPath $PSScriptRoot).Path
        if ($ResolvedTestRoot.StartsWith($ResolvedTestsDir, [System.StringComparison]::OrdinalIgnoreCase)) {
            Remove-Item -LiteralPath $ResolvedTestRoot -Recurse -Force
        }
    }
}
