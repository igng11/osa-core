param(
    [Parameter(Mandatory = $true)]
    [string]$TargetProject,

    [ValidateSet("codex", "claude")]
    [string]$Integration = "codex"
)

$ErrorActionPreference = "Stop"

$SourceRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$DesignSystemSource = Join-Path $SourceRoot "design-system"
$PresetSource = Join-Path $SourceRoot "preset"

# Cada entrada describe un engine reusable y la extension de Spec Kit que lo
# expone. Agregar un nuevo sistema OSA (engine + extension) es agregar una
# entrada aca, no duplicar el resto del instalador. `Runtime` declara que
# tipo de runtime necesita ese engine ("python", "node" o "none"); el resto
# de sus campos son especificos de ese runtime.
$OsaSystems = @(
    @{
        EngineName      = "docx"
        Runtime         = "python"
        EngineFiles     = @("engine.py", "components.py", "plan_builder.py", "a4_pieces.py", "builder.py")
        Dependencies    = @("PyYAML", "python-docx", "Pillow")
        ImportPackages  = @("yaml", "docx", "PIL")
        ExtensionId     = "osa-doc"
        ExtensionLabel  = "Extension osa-doc"
        EngineLabel     = "OSA Doc engine"
    },
    @{
        # osa-slides no tiene runtime Python: su engine es html-dom (Node,
        # ver $OsaNodeEngines abajo). Runtime "none" registra la extension
        # sin crear .venv.
        EngineName      = $null
        Runtime         = "none"
        EngineFiles     = @()
        Dependencies    = @()
        ImportPackages  = @()
        ExtensionId     = "osa-slides"
        ExtensionLabel  = "Extension osa-slides"
        EngineLabel     = "OSA Slides (engine html-dom, Node)"
    },
    @{
        # osa-email no tiene engine propio: el agente compone el HTML final
        # directamente a partir de la spec y de la identidad OSA
        # (design-system/osa-revops/15_Mailing.md), sin renderer intermedio.
        # Runtime "none" (EngineFiles vacio) es la senal que el resto del
        # instalador usa para saltear por completo la creacion de runtime/
        # .venv de este sistema.
        EngineName      = $null
        Runtime         = "none"
        EngineFiles     = @()
        Dependencies    = @()
        ImportPackages  = @()
        ExtensionId     = "osa-email"
        ExtensionLabel  = "Extension osa-email"
        EngineLabel     = "OSA Email (sin runtime propio)"
    }
)

foreach ($System in $OsaSystems) {
    $System.EngineSource = Join-Path $SourceRoot "engines\$($System.EngineName)"
    $System.ExtensionSource = Join-Path $SourceRoot "extensions\$($System.ExtensionId)"
}

# Engines con runtime Node: no tienen extension de Spec Kit propia -- hoy
# `html-dom` es el engine de la extension "osa-slides" (ver
# osa-slides-build.md). Agregar un engine Node nuevo es agregar una entrada
# aca, no reescribir este bloque.
$OsaNodeEngines = @(
    @{
        EngineName      = "html-dom"
        Runtime         = "node"
        ExtensionId     = "osa-slides"
        EngineLabel     = "OSA Slides html-dom engine"
        # Archivos/directorios de runtime real; explicitamente NO se copia
        # node_modules (lo genera pnpm en el destino) ni screenshot_resolved.mjs
        # (herramienta de depuracion manual, no la usa bin/export.js).
        TopLevelFiles   = @("package.json", "pnpm-lock.yaml", "PATCHES.md")
        Dirs            = @("bin", "lib", "vendor")
        BinEntry        = "bin\export.js"
    }
)

foreach ($NodeEngine in $OsaNodeEngines) {
    $NodeEngine.EngineSource = Join-Path $SourceRoot "engines\$($NodeEngine.EngineName)"
}

# Identidad OSA: el paquete del sistema de diseno se copia tal cual (sin las
# muestras/exportaciones, que no son parte del sistema) y osa-config.yml lo
# conecta con los engines. El core no guarda valores de marca propios.
$IdentityPackage = "osa-revops"
$IdentityExclude = @("exports", "Muestras", "archived")

$RequiredPaths = @(
    (Join-Path $DesignSystemSource "osa-config.yml"),
    (Join-Path $DesignSystemSource "$IdentityPackage\01_Sistema.md"),
    (Join-Path $DesignSystemSource "$IdentityPackage\tokens.json"),
    (Join-Path $DesignSystemSource "$IdentityPackage\tokens.css"),
    (Join-Path $DesignSystemSource "fonts\inter\Inter-Regular.ttf"),
    (Join-Path $DesignSystemSource "slides\SLIDES-GUIDE.md"),
    (Join-Path $DesignSystemSource "slides\tools\visual-quality-check.mjs"),
    (Join-Path $DesignSystemSource "slides\patrones\patrones.css"),
    (Join-Path $DesignSystemSource "slides\patrones\patrones.html"),
    (Join-Path $PresetSource "preset.yml")
)

foreach ($System in $OsaSystems) {
    $RequiredPaths += Join-Path $System.ExtensionSource "extension.yml"
}

foreach ($NodeEngine in $OsaNodeEngines) {
    foreach ($NodeFile in $NodeEngine.TopLevelFiles) {
        $RequiredPaths += Join-Path $NodeEngine.EngineSource $NodeFile
    }
    $RequiredPaths += Join-Path $NodeEngine.EngineSource $NodeEngine.BinEntry
}

foreach ($RequiredPath in $RequiredPaths) {
    if (-not (Test-Path -LiteralPath $RequiredPath -PathType Leaf)) {
        throw "Falta un recurso requerido de OSA Core: $RequiredPath"
    }
}

foreach ($NodeEngine in $OsaNodeEngines) {
    foreach ($NodeDir in $NodeEngine.Dirs) {
        $RequiredDir = Join-Path $NodeEngine.EngineSource $NodeDir
        if (-not (Test-Path -LiteralPath $RequiredDir -PathType Container)) {
            throw "Falta un directorio requerido del engine $($NodeEngine.EngineName): $RequiredDir"
        }
    }
}

if (-not (Test-Path -LiteralPath $TargetProject -PathType Container)) {
    throw "No existe el proyecto destino: $TargetProject"
}

$Uv = Get-Command uv -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
$Specify = Get-Command specify -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1

if ($null -eq $Uv) {
    throw "uv es obligatorio para instalar los runtimes OSA y no se encontro en PATH."
}

if ($null -eq $Specify) {
    throw "Spec Kit (comando specify) es obligatorio y no se encontro en PATH."
}

$Node = Get-Command node -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
$Pnpm = Get-Command pnpm -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1

if ($OsaNodeEngines.Count -gt 0) {
    if ($null -eq $Node) {
        throw "Node.js es obligatorio para instalar el engine html-dom de OSA Slides V2 y no se encontro 'node' en PATH. Instalar Node.js (https://nodejs.org) antes de continuar."
    }

    if ($null -eq $Pnpm) {
        throw (
            "pnpm es obligatorio para instalar las dependencias del engine html-dom de OSA Slides V2 " +
            "y no se encontro 'pnpm' en PATH. No existe todavia otra estrategia de package manager Node " +
            "estandar en OSA, asi que el instalador no reemplaza esto con una instalacion global " +
            "silenciosa: instalar pnpm explicitamente (por ejemplo 'corepack enable pnpm' o " +
            "'npm install -g pnpm') antes de continuar."
        )
    }
}

$TargetProject = (Resolve-Path -LiteralPath $TargetProject).Path
$SpecifyProject = Join-Path $TargetProject ".specify"
$DesignSystemTarget = Join-Path $TargetProject "design-system"
$OsaRoot = Join-Path $TargetProject ".osa"
$InstalledPreset = Join-Path $OsaRoot "preset"

foreach ($System in $OsaSystems) {
    $System.EngineTarget = Join-Path $OsaRoot "engines\$($System.EngineName)"
    $System.EngineVenv = Join-Path $System.EngineTarget ".venv"
    $System.EnginePython = Join-Path $System.EngineVenv "Scripts\python.exe"
    $System.ExtensionTarget = Join-Path $OsaRoot "extensions\$($System.ExtensionId)"
}

foreach ($NodeEngine in $OsaNodeEngines) {
    $NodeEngine.EngineTarget = Join-Path $OsaRoot "engines\$($NodeEngine.EngineName)"
}

Write-Host "Instalando OSA Core en:"
Write-Host "  $TargetProject"
Write-Host ""

if (-not (Test-Path -LiteralPath $SpecifyProject -PathType Container)) {
    Write-Host "Inicializando Spec Kit..."

    Push-Location $TargetProject
    try {
        $InitOutput = @(
            & $Specify.Source init --here --integration $Integration --script ps --ignore-agent-tools --non-interactive --force 2>&1
        )
        $InitExitCode = $LASTEXITCODE

        if ($InitOutput.Count -gt 0) {
            $InitOutput | ForEach-Object { Write-Host $_ }
        }

        if ($InitExitCode -ne 0) {
            $InitText = $InitOutput -join [Environment]::NewLine
            $GitRequired = $InitText -match "(?i)(not a git repository|git repository.*required|requires? (a )?git|git.*is required)"
            $GitDirectory = Join-Path $TargetProject ".git"

            if ($GitRequired -and -not (Test-Path -LiteralPath $GitDirectory)) {
                $Git = Get-Command git -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
                if ($null -eq $Git) {
                    throw "Spec Kit requiere Git para inicializar el proyecto, pero git no esta disponible en PATH."
                }

                Write-Host "Spec Kit requiere Git; inicializando el repositorio local..."
                & $Git.Source init
                if ($LASTEXITCODE -ne 0) {
                    throw "Git no pudo inicializar el proyecto destino."
                }

                & $Specify.Source init --here --integration $Integration --script ps --ignore-agent-tools --non-interactive --force
                $InitExitCode = $LASTEXITCODE
            }

            if ($InitExitCode -ne 0) {
                throw "Spec Kit no pudo inicializar el proyecto destino."
            }
        }
    } finally {
        Pop-Location
    }

    if (-not (Test-Path -LiteralPath $SpecifyProject -PathType Container)) {
        throw "Spec Kit finalizo sin crear el directorio esperado: $SpecifyProject"
    }

    Write-Host "Spec Kit inicializado."
    Write-Host ""
} else {
    Write-Host "Spec Kit ya estaba inicializado; asegurando integracion '$Integration'..."

    Push-Location $TargetProject
    try {
        & $Specify.Source integration install $Integration --script ps
        if ($LASTEXITCODE -ne 0) { throw "Spec Kit no pudo instalar la integracion '$Integration'." }

        & $Specify.Source integration use $Integration
        if ($LASTEXITCODE -ne 0) { throw "Spec Kit no pudo activar la integracion '$Integration'." }
    } finally {
        Pop-Location
    }

    Write-Host ""
}

New-Item -ItemType Directory -Force $DesignSystemTarget | Out-Null
Copy-Item -LiteralPath (Join-Path $DesignSystemSource "osa-config.yml") -Destination $DesignSystemTarget -Force
Copy-Item -LiteralPath (Join-Path $DesignSystemSource "fonts") -Destination $DesignSystemTarget -Recurse -Force
Copy-Item -LiteralPath (Join-Path $DesignSystemSource "slides") -Destination $DesignSystemTarget -Recurse -Force

# El paquete se reemplaza completo en cada instalacion para que una version
# nueva no deje archivos viejos mezclados.
$IdentitySource = Join-Path $DesignSystemSource $IdentityPackage
$IdentityTarget = Join-Path $DesignSystemTarget $IdentityPackage
if (Test-Path -LiteralPath $IdentityTarget) {
    Remove-Item -LiteralPath $IdentityTarget -Recurse -Force
}
New-Item -ItemType Directory -Force $IdentityTarget | Out-Null
$IdentitySourceFull = (Resolve-Path -LiteralPath $IdentitySource).Path
Get-ChildItem -LiteralPath $IdentitySourceFull -Recurse -File | ForEach-Object {
    $Relative = $_.FullName.Substring($IdentitySourceFull.Length).TrimStart('\', '/')
    $Parts = $Relative -split '[\\/]'
    $Excluded = @($Parts | Where-Object { $IdentityExclude -contains $_ }).Count -gt 0
    if (-not $Excluded) {
        $Destination = Join-Path $IdentityTarget $Relative
        New-Item -ItemType Directory -Force (Split-Path -Parent $Destination) | Out-Null
        Copy-Item -LiteralPath $_.FullName -Destination $Destination -Force
    }
}

New-Item -ItemType Directory -Force $InstalledPreset | Out-Null
Copy-Item -LiteralPath (Join-Path $PresetSource "preset.yml") -Destination $InstalledPreset -Force
Copy-Item -LiteralPath (Join-Path $PresetSource "templates") -Destination $InstalledPreset -Recurse -Force

foreach ($System in $OsaSystems) {
    if ($System.EngineFiles.Count -gt 0) {
        New-Item -ItemType Directory -Force $System.ExtensionTarget, $System.EngineTarget | Out-Null
    } else {
        New-Item -ItemType Directory -Force $System.ExtensionTarget | Out-Null
    }

    Copy-Item -LiteralPath (Join-Path $System.ExtensionSource "extension.yml") -Destination $System.ExtensionTarget -Force
    Copy-Item -LiteralPath (Join-Path $System.ExtensionSource "commands") -Destination $System.ExtensionTarget -Recurse -Force
    Copy-Item -LiteralPath (Join-Path $System.ExtensionSource "templates") -Destination $System.ExtensionTarget -Recurse -Force

    if ($System.EngineFiles.Count -eq 0) {
        Write-Host "$($System.ExtensionLabel) instalada; no requiere runtime propio (el agente compone el output directamente)."
        continue
    }

    foreach ($EngineFile in $System.EngineFiles) {
        $SourceFile = Join-Path $System.EngineSource $EngineFile

        if (-not (Test-Path -LiteralPath $SourceFile -PathType Leaf)) {
            throw "Falta un archivo requerido del engine $($System.EngineName): $SourceFile"
        }

        Copy-Item -LiteralPath $SourceFile -Destination (Join-Path $System.EngineTarget $EngineFile) -Force
    }

    if (-not (Test-Path -LiteralPath $System.EnginePython -PathType Leaf)) {
        Write-Host "Creando runtime $($System.EngineLabel) con uv..."
        & $Uv.Source venv $System.EngineVenv

        if ($LASTEXITCODE -ne 0 -or -not (Test-Path -LiteralPath $System.EnginePython -PathType Leaf)) {
            throw "uv no pudo crear el entorno virtual $($System.EngineLabel): $($System.EngineVenv)"
        }
    }

    Write-Host "Verificando dependencias del runtime $($System.EngineLabel)..."
    & $Uv.Source pip install --python $System.EnginePython @($System.Dependencies)

    if ($LASTEXITCODE -ne 0) {
        throw "uv no pudo instalar/verificar las dependencias del runtime $($System.EngineLabel)."
    }

    $ImportPackages = $System.ImportPackages -join ", "
    $ImportModules = ($System.EngineFiles | ForEach-Object { [IO.Path]::GetFileNameWithoutExtension($_) }) -join ", "

    Push-Location $System.EngineTarget
    try {
        & $System.EnginePython -B -c "import $ImportPackages; import $ImportModules"
    } finally {
        Pop-Location
    }

    if ($LASTEXITCODE -ne 0) {
        throw "El runtime $($System.EngineLabel) no puede importar sus dependencias o modulos."
    }

    Write-Host "Runtime $($System.EngineLabel) listo."
}

foreach ($NodeEngine in $OsaNodeEngines) {
    New-Item -ItemType Directory -Force $NodeEngine.EngineTarget | Out-Null

    foreach ($NodeFile in $NodeEngine.TopLevelFiles) {
        Copy-Item -LiteralPath (Join-Path $NodeEngine.EngineSource $NodeFile) -Destination $NodeEngine.EngineTarget -Force
    }
    foreach ($NodeDir in $NodeEngine.Dirs) {
        Copy-Item -LiteralPath (Join-Path $NodeEngine.EngineSource $NodeDir) -Destination $NodeEngine.EngineTarget -Recurse -Force
    }

    Write-Host "Instalando dependencias Node de $($NodeEngine.EngineLabel) con pnpm..."
    Write-Host "(si pnpm no tiene los paquetes en su store local, esto descarga sus dependencias por red la primera vez)"

    Push-Location $NodeEngine.EngineTarget
    try {
        & $Pnpm.Source install --prod --frozen-lockfile
        $PnpmExitCode = $LASTEXITCODE
    } finally {
        Pop-Location
    }

    if ($PnpmExitCode -ne 0) {
        throw "pnpm no pudo instalar las dependencias de $($NodeEngine.EngineLabel)."
    }

    Write-Host "Verificando runtime $($NodeEngine.EngineLabel) (Node + resolucion de Chromium)..."
    Write-Host "(si esta maquina no tiene Chrome/Edge del sistema ni una descarga previa de Puppeteer, esto descarga Chrome headless una sola vez, ~150 MB, y lo cachea en el perfil del usuario para instalaciones futuras)"

    $VerifyDir = Join-Path $NodeEngine.EngineTarget ".install-verify"
    New-Item -ItemType Directory -Force $VerifyDir | Out-Null
    $VerifyHtml = Join-Path $VerifyDir "verify.html"
    $VerifyPptx = Join-Path $VerifyDir "verify.pptx"

    Set-Content -Encoding UTF8 -LiteralPath $VerifyHtml -Value @'
<!DOCTYPE html>
<html><head><meta charset="UTF-8"><title>OSA install verification</title></head>
<body>
<section class="slide" style="position:relative;width:1920px;height:1080px;background:#FFFFFF;display:flex;align-items:center;justify-content:center;">
  <h1 style="font-family:sans-serif;font-size:48px;color:#0A0A0A;">OSA install verification</h1>
</section>
</body></html>
'@

    try {
        & node (Join-Path $NodeEngine.EngineTarget $NodeEngine.BinEntry) $VerifyHtml --output $VerifyPptx --title "OSA install verification"
        $VerifyExitCode = $LASTEXITCODE
    } finally {
        Remove-Item -LiteralPath $VerifyDir -Recurse -Force -ErrorAction SilentlyContinue
    }

    if ($VerifyExitCode -ne 0) {
        throw "El runtime $($NodeEngine.EngineLabel) no pudo generar un PPTX de verificacion (Node/Chromium). Revisar la salida anterior."
    }

    Write-Host "Runtime $($NodeEngine.EngineLabel) listo (Chromium ejecutable confirmado)."
}

Push-Location $TargetProject
try {
    & $Specify.Source preset remove osa-core 2>$null | Out-Null
    & $Specify.Source preset add --dev $InstalledPreset --priority 1
    if ($LASTEXITCODE -ne 0) { throw "Spec Kit no pudo instalar el preset OSA Core." }

    foreach ($System in $OsaSystems) {
        & $Specify.Source extension remove $System.ExtensionId --force 2>$null | Out-Null
        & $Specify.Source extension add --dev $System.ExtensionTarget --force --priority 1
        if ($LASTEXITCODE -ne 0) { throw "Spec Kit no pudo instalar la extension $($System.ExtensionId)." }
    }

    Write-Host ""
    Write-Host "Verificando preset..."
    & $Specify.Source preset resolve spec-template
    if ($LASTEXITCODE -ne 0) { throw "Spec Kit no pudo resolver el preset OSA Core." }
} finally {
    Pop-Location
}

Write-Host ""
Write-Host "OSA Core instalado."
Write-Host "Design system: $DesignSystemTarget"
Write-Host "Preset local: $InstalledPreset"

foreach ($System in $OsaSystems) {
    Write-Host "$($System.ExtensionLabel): $($System.ExtensionTarget)"
    if ($System.EngineFiles.Count -gt 0) {
        Write-Host "$($System.EngineLabel): $($System.EngineTarget)"
    }
}

foreach ($NodeEngine in $OsaNodeEngines) {
    Write-Host "$($NodeEngine.EngineLabel): $($NodeEngine.EngineTarget)"
}
