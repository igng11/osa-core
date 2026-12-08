param()

$ErrorActionPreference = "Stop"

$OsaCore = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$BuildPolicy = Join-Path $OsaCore "extensions\osa-doc\commands\osa-doc-build.md"

function Assert-True {
    param([bool]$Condition, [string]$Message)
    if (-not $Condition) { throw "FAIL: $Message" }
}

$Policy = Get-Content -Raw -Encoding UTF8 -LiteralPath $BuildPolicy

# El build default DEBE: generar document-plan.yml, usar el engine oficial,
# validar estructuralmente, entregar el DOCX y terminar.
Assert-True ($Policy -match "document-plan\.yml") "el build default ya no genera document-plan.yml"
Assert-True ($Policy -match "engine oficial") "el build default ya no exige el engine oficial OSA Doc"
Assert-True ($Policy -match "(?i)validaci.n estructural") "el build default ya no valida estructuralmente"
Assert-True ($Policy -match "\.docx") "el build default ya no entrega un DOCX"

# El build default NO DEBE exigir QA visual iterativo, render->correccion,
# Word COM ni LibreOffice/soffice.
Assert-True (-not ($Policy -match "(?i)obligatoriamente[\s\S]{0,80}renderizar")) "el build default todavia obliga a renderizar el DOCX"
Assert-True (-not ($Policy -match "(?i)volver a renderizar")) "el build default todavia exige volver a renderizar"
Assert-True (-not ($Policy -match "(?i)repetir hasta que la revisi.n visual pase")) "el build default todavia exige repetir hasta pasar una revision visual"
Assert-True (-not ($Policy -match "(?i)inspeccionar visualmente")) "el build default todavia exige inspeccion visual obligatoria"
Assert-True (-not ($Policy -match "(?i)(usar|usando|ejecutar|abrir|convertir)[^\n]{0,60}(libreoffice|soffice)")) "el build default todavia depende de LibreOffice/soffice"
Assert-True (-not ($Policy -match "(?i)(usar|usando|ejecutar|abrir)[^\n]{0,60}word\s*\(?com\)?")) "el build default todavia depende de Word COM"
Assert-True ($Policy -match "(?i)ni libreoffice") "la policy no descarta explicitamente LibreOffice/soffice del build default"
Assert-True ($Policy -match "(?i)word \(com\)") "la policy no descarta explicitamente Word COM del build default"

# La policy debe declarar explicitamente que la validacion es estructural,
# no visual, y que el render iterativo es opcional y no default.
Assert-True ($Policy -match "(?i)no renderiza el\s*docx") "la policy no aclara que el build default no renderiza el DOCX"
Assert-True ($Policy -match "(?i)paso opcional") "la policy no aclara que la revision visual iterativa es opcional"

Write-Host "PASS: build default es estructural, sin render/QA visual obligatorio ni Word COM/LibreOffice"
