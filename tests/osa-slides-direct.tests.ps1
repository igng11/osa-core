param()

$ErrorActionPreference = "Stop"

$OsaCore = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$Installer = Join-Path $OsaCore "install-osa.ps1"
$ExtensionYml = Join-Path $OsaCore "extensions\osa-slides\extension.yml"
$GeneratePolicy = Join-Path $OsaCore "extensions\osa-slides\commands\osa-slides.md"
$BuildPolicy = Join-Path $OsaCore "extensions\osa-slides\commands\osa-slides-build.md"
$DirectPolicy = Join-Path $OsaCore "extensions\osa-slides\commands\osa-slides-direct.md"
$TestRoot = Join-Path $PSScriptRoot ".tmp-osa-slides-direct"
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

    & $Installer -TargetProject $Target

    $InstalledDirect = Join-Path $Target ".osa\extensions\osa-slides\commands\osa-slides-direct.md"
    $InstalledGenerate = Join-Path $Target ".osa\extensions\osa-slides\commands\osa-slides.md"
    $InstalledBuild = Join-Path $Target ".osa\extensions\osa-slides\commands\osa-slides-build.md"

    Assert-True (Test-Path -LiteralPath $InstalledGenerate -PathType Leaf) "no se instalo el comando generate de osa-slides"
    Assert-True (Test-Path -LiteralPath $InstalledBuild -PathType Leaf) "no se instalo el comando build de osa-slides"
    Assert-True (Test-Path -LiteralPath $InstalledDirect -PathType Leaf) "no se instalo el comando directo de osa-slides"
    Assert-True (
        (Get-FileHash -LiteralPath $InstalledGenerate).Hash -eq (Get-FileHash -LiteralPath $GeneratePolicy).Hash
    ) "el comando generate instalado no coincide con la fuente"
    Assert-True (
        (Get-FileHash -LiteralPath $InstalledBuild).Hash -eq (Get-FileHash -LiteralPath $BuildPolicy).Hash
    ) "el comando build instalado no coincide con la fuente"

    # Registro valido en extension.yml: los 3 comandos existen y siguen el
    # patron speckit.{extension}.{command} exigido por Spec Kit.
    $ExtensionYmlText = Get-Content -Raw -Encoding UTF8 -LiteralPath $ExtensionYml
    Assert-True ($ExtensionYmlText -match 'name:\s*"speckit\.osa-slides\.generate"') "no se registro speckit.osa-slides.generate"
    Assert-True ($ExtensionYmlText -match 'name:\s*"speckit\.osa-slides\.build"') "no se registro speckit.osa-slides.build"
    Assert-True ($ExtensionYmlText -match 'name:\s*"speckit\.osa-slides\.direct"') "no se registro speckit.osa-slides.direct"
    Assert-True ($ExtensionYmlText -match 'file:\s*"commands/osa-slides-direct\.md"') "el comando directo no apunta al archivo correcto"

    $DirectText = Get-Content -Raw -Encoding UTF8 -LiteralPath $DirectPolicy

    # El modo directo reutiliza generate + build, en orden, igual que osa-doc-direct.
    Assert-True ($DirectText -match "speckit-osa-slides-generate") "el modo directo no reutiliza el comando generate"
    Assert-True ($DirectText -match "speckit-osa-slides-build") "el modo directo no reutiliza el comando build"
    Assert-True ($DirectText.IndexOf("speckit-osa-slides-generate") -lt $DirectText.IndexOf("speckit-osa-slides-build")) "el orden generate -> build no esta garantizado"

    # El slug se toma automaticamente del resultado de generate.
    Assert-True ($DirectText -match "(?i)tomar.*slug.*de la ruta real") "el slug no se obtiene automaticamente del resultado de generate"
    Assert-True (-not ($DirectText -match "(?i)pedir(le)?.*slug|solicitar.*slug")) "el modo directo le pide el slug al usuario"

    # Los placeholders no bloqueantes atraviesan todo el flujo.
    Assert-True ($DirectText -match "\[NEEDS CONTENT: \.\.\.\]") "no se preserva la regla de NEEDS CONTENT"
    Assert-True ($DirectText -match "(?i)no son bloqueos") "no se aclara que los placeholders no bloqueantes no detienen el flujo"

    # DESIGN CONFLICT sin resolver detiene el flujo antes del build.
    $ConflictIndex = $DirectText.IndexOf("[DESIGN CONFLICT")
    $BuildStepIndex = $DirectText.IndexOf("Step 3")
    Assert-True ($ConflictIndex -ge 0 -and $ConflictIndex -lt $BuildStepIndex) "DESIGN CONFLICT no se evalua antes del paso de build"
    Assert-True ($DirectText -match "(?i)detenerse aqu. y reportar") "DESIGN CONFLICT no detiene explicitamente el flujo directo"

    # El modo directo no habilita QA visual iterativo propio.
    Assert-True (-not ($DirectText -match "(?i)renderizar el pptx|volver a renderizar|repetir hasta que la revision visual pase")) "el modo directo agrega su propio ciclo de QA visual iterativo"
    Assert-True ($DirectText -match "(?i)no agregar ninguna verificaci.n visual adicional") "el modo directo no aclara que no agrega QA visual propio"

    # El build de osa-slides no exige render/PowerPoint/LibreOffice/COM.
    $BuildText = Get-Content -Raw -Encoding UTF8 -LiteralPath $BuildPolicy
    Assert-True (
        -not ($BuildText -match "(?i)(usar|usando|ejecutar|abrir)[^\n]{0,60}(powerpoint|libreoffice|soffice)")
    ) "el build de osa-slides depende de PowerPoint/LibreOffice"
    Assert-True ($BuildText -match "(?i)no abre powerpoint") "la policy no descarta explicitamente PowerPoint del build default"
    Assert-True ($BuildText -match "(?i)ni libreoffice") "la policy no descarta explicitamente LibreOffice/soffice del build default"
    Assert-True ($BuildText -match "(?i)no renderiza el\s*pptx") "el build de osa-slides no aclara que no renderiza"
    Assert-True ($BuildText -match "(?i)a:gradFill") "el build de osa-slides no descarta explicitamente el gradiente OOXML"

    Write-Host "PASS: modo directo osa-slides-direct registrado, orquesta generate+build y no exige QA visual/PowerPoint"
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
