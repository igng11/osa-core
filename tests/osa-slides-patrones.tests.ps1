param()

# Catalogo de patrones de slide (design-system/slides/patrones/):
# - existe, solo usa variables de tokens.css del paquete (sin hex) y assets por clave;
# - la guia, los comandos y el instalador lo referencian;
# - se exporta a PPTX con el engine html-dom y pasa el Visual Quality Gate.

$ErrorActionPreference = "Stop"

$OsaCore = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$DesignSystem = Join-Path $OsaCore "design-system"
$PatronesDir = Join-Path $DesignSystem "slides\patrones"
$EngineRoot = Join-Path $OsaCore "engines\html-dom"
$ExportJs = Join-Path $EngineRoot "bin\export.js"
$VqCheck = Join-Path $DesignSystem "slides\tools\visual-quality-check.mjs"
$TestRoot = Join-Path $PSScriptRoot ".tmp-osa-slides-patrones"

function Assert-True {
    param([bool]$Condition, [string]$Message)
    if (-not $Condition) { throw "FAIL: $Message" }
}

try {
    if (Test-Path $TestRoot) { Remove-Item -LiteralPath $TestRoot -Recurse -Force }
    New-Item -ItemType Directory -Force $TestRoot | Out-Null

    $CssPath = Join-Path $PatronesDir "patrones.css"
    $HtmlPath = Join-Path $PatronesDir "patrones.html"
    Assert-True (Test-Path -LiteralPath $CssPath -PathType Leaf) "falta design-system/slides/patrones/patrones.css"
    Assert-True (Test-Path -LiteralPath $HtmlPath -PathType Leaf) "falta design-system/slides/patrones/patrones.html"

    $Css = Get-Content -Raw -Encoding UTF8 -LiteralPath $CssPath
    $Html = Get-Content -Raw -Encoding UTF8 -LiteralPath $HtmlPath

    # Sin valores de marca copiados (sin hex). Las familias por peso (Inter Light / Inter /
    # Inter Medium) son el mecanismo de fuentes de SLIDES-GUIDE.md, no un valor copiado.
    foreach ($Pair in @(@("patrones.css", $Css), @("patrones.html", $Html))) {
        $Name = $Pair[0]; $Text = $Pair[1]
        Assert-True (-not ($Text -match '#[0-9A-Fa-f]{3}(?:[0-9A-Fa-f]{3})?\b')) "$Name tiene un color hex literal (usar variables de tokens.css)"
        Assert-True (-not ($Text -match 'font-weight\s*:\s*(bold|[6-9]00)')) "$Name usa negrita"
        Assert-True (-not ($Text -match 'file:///|data:')) "$Name tiene rutas file:/// o data-URIs"
    }
    Assert-True ($Css -match 'var\(--navy\)') "patrones.css no usa las variables de tokens.css"

    # El HTML enlaza los tokens del paquete y el CSS del catalogo, y nombra los assets por clave.
    Assert-True ($Html -match 'href="\.\./\.\./osa-revops/tokens\.css"') "patrones.html no enlaza ../../osa-revops/tokens.css"
    Assert-True ($Html -match 'href="patrones\.css"') "patrones.html no enlaza patrones.css"
    Assert-True ($Html -match 'osa-asset://cristales\.') "patrones.html no usa assets por clave (osa-asset://)"
    Assert-True ($Html -match 'osa-inline-svg:icons\.') "patrones.html no usa iconos por clave (osa-inline-svg)"
    Assert-True (-not ($Html -match '<img[^>]+src="(?!osa-asset://)')) "patrones.html tiene una imagen fuera de osa-asset://"
    $SlideCount = ([regex]::Matches($Html, '<section class="slide"')).Count
    Assert-True ($SlideCount -ge 10) "patrones.html deberia tener al menos 10 patrones (tiene $SlideCount)"

    # Las claves de assets existen en osa-config.yml.
    $Config = Get-Content -Raw -Encoding UTF8 -LiteralPath (Join-Path $DesignSystem "osa-config.yml")
    $Keys = [regex]::Matches($Html, '(?:osa-asset://|osa-inline-svg:)([a-z_]+)\.([a-z0-9_]+)') | ForEach-Object { $_.Groups[2].Value } | Sort-Object -Unique
    foreach ($Key in $Keys) {
        Assert-True ($Config -match "(?m)^\s+${Key}\s*:") "la clave de asset '$Key' no esta en osa-config.yml"
    }

    # La guia, los comandos y el instalador lo referencian.
    $Guide = Get-Content -Raw -Encoding UTF8 -LiteralPath (Join-Path $DesignSystem "slides\SLIDES-GUIDE.md")
    Assert-True ($Guide -match 'Cat.logo de patrones' -and $Guide -match 'patrones/patrones\.css') "SLIDES-GUIDE.md no documenta el catalogo"
    $Build = Get-Content -Raw -Encoding UTF8 -LiteralPath (Join-Path $OsaCore "extensions\osa-slides\commands\osa-slides-build.md")
    Assert-True ($Build -match 'design-system/slides/patrones/') "osa-slides-build.md no manda a consultar el catalogo"
    $Installer = Get-Content -Raw -Encoding UTF8 -LiteralPath (Join-Path $OsaCore "install-osa.ps1")
    Assert-True ($Installer -match 'slides\\patrones\\patrones\.css' -and $Installer -match 'slides\\patrones\\patrones\.html') "install-osa.ps1 no exige el catalogo"

    # Exporta con html-dom desde una copia con la misma estructura relativa
    # (el HTML resuelto queda junto al PPTX y resuelve los enlaces desde ahi).
    $MirrorPatrones = Join-Path $TestRoot "design-system\slides\patrones"
    $MirrorPackage = Join-Path $TestRoot "design-system\osa-revops"
    New-Item -ItemType Directory -Force $MirrorPatrones, $MirrorPackage | Out-Null
    Copy-Item -LiteralPath $CssPath, $HtmlPath -Destination $MirrorPatrones
    Copy-Item -LiteralPath (Join-Path $DesignSystem "osa-revops\tokens.css") -Destination $MirrorPackage
    $OutputPptx = Join-Path $MirrorPatrones "patrones.pptx"

    & node $ExportJs (Join-Path $MirrorPatrones "patrones.html") --output $OutputPptx --title "Patrones" 2>&1 | Out-String | Write-Host
    Assert-True ($LASTEXITCODE -eq 0) "export.js fallo al exportar el catalogo"
    Assert-True (Test-Path -LiteralPath $OutputPptx -PathType Leaf) "no se genero el PPTX del catalogo"

    Add-Type -AssemblyName System.IO.Compression.FileSystem
    $Zip = [System.IO.Compression.ZipFile]::OpenRead($OutputPptx)
    try {
        $SlideEntries = @($Zip.Entries | Where-Object { $_.FullName -match '^ppt/slides/slide\d+\.xml$' })
        Assert-True ($SlideEntries.Count -eq $SlideCount) "el PPTX tiene $($SlideEntries.Count) slides; se esperaban $SlideCount"
        foreach ($Entry in $SlideEntries) {
            $Reader = New-Object System.IO.StreamReader($Entry.Open())
            try { $Xml = $Reader.ReadToEnd() } finally { $Reader.Dispose() }
            Assert-True ($Xml -match '<a:t>' -and $Xml -match '<p:sp>') "$($Entry.FullName) no tiene texto nativo ni formas"
            Assert-True (-not ($Xml -match '<a:off x="-')) "$($Entry.FullName) tiene una caja que empieza fuera del canvas"
        }
        Assert-True (@($Zip.Entries | Where-Object { $_.FullName -like 'ppt/media/*' }).Count -gt 0) "el PPTX no tiene media (cristal, sello, iconos)"
    } finally {
        $Zip.Dispose()
    }

    $Resolved = Join-Path $MirrorPatrones "patrones.resolved.html"
    $Vq = & node $VqCheck --engine-root $EngineRoot --html $Resolved 2>&1 | Out-String
    Write-Host $Vq
    Assert-True (-not ($Vq -match 'BLOCK')) "el Visual Quality Gate bloquea alguna slide del catalogo"
    Assert-True ($Vq -match 'Overall: PASS') "el catalogo no pasa el Visual Quality Gate limpio"

    Write-Host "PASS: osa-slides-patrones"
} finally {
    if (Test-Path $TestRoot) { Remove-Item -LiteralPath $TestRoot -Recurse -Force -ErrorAction SilentlyContinue }
}
