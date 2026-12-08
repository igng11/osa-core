param()

$ErrorActionPreference = "Stop"

$OsaCore = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$Installer = Join-Path $OsaCore "install-osa.ps1"
$TestRoot = Join-Path $PSScriptRoot ".tmp-install-osa-integration"
$FakeBin = Join-Path $TestRoot "bin"
$SpecifyLog = Join-Path $TestRoot "specify.log"
$OriginalPath = $env:PATH

function Assert-True {
    param([bool]$Condition, [string]$Message)
    if (-not $Condition) { throw "FAIL: $Message" }
}

function Reset-SpecifyLog {
    if (Test-Path -LiteralPath $SpecifyLog) {
        Remove-Item -LiteralPath $SpecifyLog -Force
    }
}

function Get-SpecifyCalls {
    if (-not (Test-Path -LiteralPath $SpecifyLog)) { return @() }
    return @(Get-Content -LiteralPath $SpecifyLog)
}

try {
    if (Test-Path $TestRoot) {
        Remove-Item -LiteralPath $TestRoot -Recurse -Force
    }

    New-Item -ItemType Directory -Force $FakeBin | Out-Null

    @"
@echo off
echo %*>>"$SpecifyLog"
if "%1 %2"=="init --here" mkdir ".specify" 2>nul
exit /b 0
"@ | Set-Content -Encoding Ascii (Join-Path $FakeBin "specify.cmd")

    $env:PATH = "$FakeBin;$OriginalPath"

    # 1. Sin -Integration => default codex, en un target sin Spec Kit todavia.
    $DefaultTarget = Join-Path $TestRoot "default-consumer"
    New-Item -ItemType Directory -Force $DefaultTarget | Out-Null
    Reset-SpecifyLog
    & $Installer -TargetProject $DefaultTarget
    $Calls = Get-SpecifyCalls
    Assert-True (($Calls -join "`n") -match "init --here --integration codex ") "sin -Integration debia inicializar con codex"

    # 2. -Integration codex explicito, en un target sin Spec Kit todavia.
    $CodexTarget = Join-Path $TestRoot "codex-consumer"
    New-Item -ItemType Directory -Force $CodexTarget | Out-Null
    Reset-SpecifyLog
    & $Installer -TargetProject $CodexTarget -Integration codex
    $Calls = Get-SpecifyCalls
    Assert-True (($Calls -join "`n") -match "init --here --integration codex ") "-Integration codex debia inicializar con codex"

    # 3. -Integration claude, en un target sin Spec Kit todavia.
    $ClaudeTarget = Join-Path $TestRoot "claude-consumer"
    New-Item -ItemType Directory -Force $ClaudeTarget | Out-Null
    Reset-SpecifyLog
    & $Installer -TargetProject $ClaudeTarget -Integration claude
    $Calls = Get-SpecifyCalls
    Assert-True (($Calls -join "`n") -match "init --here --integration claude ") "-Integration claude debia inicializar con claude"

    # 4. Segunda instalacion (target que ya tiene Spec Kit): no debe reinicializar,
    #    debe asegurar la integracion solicitada con los mecanismos oficiales de Spec Kit.
    Reset-SpecifyLog
    & $Installer -TargetProject $ClaudeTarget -Integration claude
    $Calls = Get-SpecifyCalls
    $CallsText = $Calls -join "`n"
    Assert-True (-not ($CallsText -match "init --here")) "la segunda instalacion no debia reinicializar Spec Kit"
    Assert-True ($CallsText -match "integration install claude ") "la segunda instalacion debia asegurar la integracion claude instalada"
    Assert-True ($CallsText -match "integration use claude") "la segunda instalacion debia activar la integracion claude"

    Write-Host "PASS: -Integration default/codex/claude y activacion idempotente sobre Spec Kit existente"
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
