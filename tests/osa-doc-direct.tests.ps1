param()

$ErrorActionPreference = "Stop"

$OsaCore = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$Installer = Join-Path $OsaCore "install-osa.ps1"
$ExtensionYml = Join-Path $OsaCore "extensions\osa-doc\extension.yml"
$GeneratePolicy = Join-Path $OsaCore "extensions\osa-doc\commands\osa-doc.md"
$BuildPolicy = Join-Path $OsaCore "extensions\osa-doc\commands\osa-doc-build.md"
$DirectPolicy = Join-Path $OsaCore "extensions\osa-doc\commands\osa-doc-direct.md"
$TestRoot = Join-Path $PSScriptRoot ".tmp-osa-doc-direct"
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

    $InstalledDirect = Join-Path $Target ".osa\extensions\osa-doc\commands\osa-doc-direct.md"
    $InstalledGenerate = Join-Path $Target ".osa\extensions\osa-doc\commands\osa-doc.md"
    $InstalledBuild = Join-Path $Target ".osa\extensions\osa-doc\commands\osa-doc-build.md"

    # 5. generate/build existentes siguen presentes e intactos, y el modo
    #    directo se instala junto a ellos sin reemplazarlos.
    Assert-True (Test-Path -LiteralPath $InstalledGenerate -PathType Leaf) "no se instalo el comando generate existente"
    Assert-True (Test-Path -LiteralPath $InstalledBuild -PathType Leaf) "no se instalo el comando build existente"
    Assert-True (Test-Path -LiteralPath $InstalledDirect -PathType Leaf) "no se instalo el nuevo comando directo"
    Assert-True (
        (Get-FileHash -LiteralPath $InstalledGenerate).Hash -eq (Get-FileHash -LiteralPath $GeneratePolicy).Hash
    ) "el comando generate instalado no coincide con la fuente (fue modificado)"
    Assert-True (
        (Get-FileHash -LiteralPath $InstalledBuild).Hash -eq (Get-FileHash -LiteralPath $BuildPolicy).Hash
    ) "el comando build instalado no coincide con la fuente (fue modificado)"

    # Registro valido en extension.yml: los 3 comandos existen y siguen el
    # patron speckit.{extension}.{command} exigido por Spec Kit.
    $ExtensionYmlText = Get-Content -Raw -Encoding UTF8 -LiteralPath $ExtensionYml
    Assert-True ($ExtensionYmlText -match 'name:\s*"speckit\.osa-doc\.generate"') "no se registro speckit.osa-doc.generate"
    Assert-True ($ExtensionYmlText -match 'name:\s*"speckit\.osa-doc\.build"') "no se registro speckit.osa-doc.build"
    Assert-True ($ExtensionYmlText -match 'name:\s*"speckit\.osa-doc\.direct"') "no se registro speckit.osa-doc.direct"
    Assert-True ($ExtensionYmlText -match 'file:\s*"commands/osa-doc-direct\.md"') "el comando directo no apunta al archivo correcto"

    $DirectText = Get-Content -Raw -Encoding UTF8 -LiteralPath $DirectPolicy

    # 1. Modo directo genera spec y luego build (los dos pasos reutilizados
    #    estan presentes y en orden).
    Assert-True ($DirectText -match "speckit-osa-doc-generate") "el modo directo no reutiliza el comando generate"
    Assert-True ($DirectText -match "speckit-osa-doc-build") "el modo directo no reutiliza el comando build"
    Assert-True ($DirectText.IndexOf("speckit-osa-doc-generate") -lt $DirectText.IndexOf("speckit-osa-doc-build")) "el orden generate -> build no esta garantizado"

    # 2. El slug se toma automaticamente del paso de generate, sin pedirselo
    #    al usuario.
    Assert-True ($DirectText -match "(?i)tomar.*slug.*de la ruta real") "el slug no se obtiene automaticamente del resultado de generate"
    Assert-True (-not ($DirectText -match "(?i)pedir(le)?.*slug|solicitar.*slug")) "el modo directo le pide el slug al usuario"

    # 3. Los placeholders no bloqueantes atraviesan todo el flujo.
    Assert-True ($DirectText -match "\[NEEDS CONTENT: \.\.\.\]") "no se preserva la regla de NEEDS CONTENT"
    Assert-True ($DirectText -match "(?i)no son bloqueos") "no se aclara que los placeholders no bloqueantes no detienen el flujo"

    # 4. DESIGN CONFLICT sin resolver detiene el flujo antes del build.
    $ConflictIndex = $DirectText.IndexOf("[DESIGN CONFLICT")
    $BuildStepIndex = $DirectText.IndexOf("Step 3")
    Assert-True ($ConflictIndex -ge 0 -and $ConflictIndex -lt $BuildStepIndex) "DESIGN CONFLICT no se evalua antes del paso de build"
    Assert-True ($DirectText -match "(?i)detenerse aqu. y reportar") "DESIGN CONFLICT no detiene explicitamente el flujo directo"
    Assert-True ($DirectText -match "(?i)no continuar autom.ticamente al step 3") "DESIGN CONFLICT no bloquea explicitamente el avance al build"

    # 6. El modo directo no habilita QA visual iterativo propio: no debe
    #    introducir un ciclo de render/inspeccion/correccion adicional al que
    #    ya define el comando build reutilizado.
    Assert-True (-not ($DirectText -match "(?i)renderizar el docx|volver a renderizar|repetir hasta que la revision visual pase")) "el modo directo agrega su propio ciclo de QA visual iterativo"
    Assert-True ($DirectText -match "(?i)no agregar ninguna verificaci.n visual adicional") "el modo directo no aclara que no agrega QA visual propio"

    Write-Host "PASS: modo directo osa-doc-direct registrado, orquesta generate+build y preserva generate/build intactos"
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
