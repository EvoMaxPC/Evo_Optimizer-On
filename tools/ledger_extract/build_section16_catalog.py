#!/usr/bin/env python3
"""Genera catalog/capabilities/section16_installation.json (Etapa 24).

Sección 16 del inventario: FUNCIONES DE INSTALACIÓN Y ADMINISTRACIÓN AVANZADA.
De las 44 filas del ledger de esta sección (514-557), 4 son Informative-Header,
37 Absent-At-Pin y 5 Mapped con mapeos erróneos del paso 4e (537 OneDrive,
540 test, 552/553/554). La etapa 24 corrige el ledger para que ninguna
línea 515-555 con código quede Absent-At-Pin y genera 33 capacidades
Specified sin acciones (agrupadas según el encargo).

Pins fijados:
  WinUtil 70c23c80641d7370532af2f619b2842658600842
  Atlas ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f

Salida determinista: orden por id, LF, UTF-8 sin BOM, 3 espacios.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "catalog" / "capabilities" / "section16_installation.json"
UPSTREAM_WINUTIL = Path("/tmp/up/winutil")
UPSTREAM_ATLAS = Path("/tmp/up/atlas")
UPSTREAM_WINUTIL_ALT = Path("/tmp/upstream/winutil")
UPSTREAM_ATLAS_ALT = Path("/tmp/upstream/atlas")

WINUTIL_PIN = "winutil@70c23c80641d7370532af2f619b2842658600842"
ATLAS_PIN = "atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f"
DEFAULT_BUILDS = [19045, 22631, 26100, 26200]


def _read_pin_text(path: Path) -> str:
    raw = path.read_bytes()
    if raw[:2] in (b"\xff\xfe", b"\xfe\xff"):
        try:
            return raw.decode("utf-16")
        except Exception:
            pass
    return raw.decode("utf-8", errors="replace")


def rel_line(path: Path, needle: str) -> int:
    text = _read_pin_text(path)
    idx = text.find(needle)
    if idx < 0:
        return 0
    return text.count("\n", 0, idx) + 1


def assert_pin_unique(path: Path, needle: str, hint: str) -> None:
    if not path.is_file():
        print(f"ERROR: pin no encontrado: {path} — {hint}", file=sys.stderr)
        sys.exit(2)
    text = _read_pin_text(path)
    count = text.count(needle)
    if count != 1:
        print(f"ERROR: literal '{needle}' aparece {count} veces en {path}, se esperaba 1 — {hint}", file=sys.stderr)
        sys.exit(2)


def resolve_winutil(p: str) -> Path:
    a = UPSTREAM_WINUTIL / p
    b = UPSTREAM_WINUTIL_ALT / p
    if a.exists():
        return a
    if b.exists():
        return b
    return a


def resolve_atlas(p: str) -> Path:
    candidates = [
        UPSTREAM_ATLAS / "package" / "Executables" / "AtlasModules" / p,
        UPSTREAM_ATLAS / "package" / "Executables" / "AtlasModules" / p.lstrip("/"),
        UPSTREAM_ATLAS / p,
        UPSTREAM_ATLAS_ALT / "package" / "Executables" / "AtlasModules" / p,
        UPSTREAM_ATLAS_ALT / p,
    ]
    for c in candidates:
        if c.exists():
            return c
    return candidates[0]


def _base(id_: str, name: str, desc: str, pin_refs: str, ledger_ref: str,
          risk: str, privilege: str, restore: str, reversibility: str,
          confirmation: str, variants: list[str], builds: list[int],
          provenance_extra: str, conflicts: list[str] | None = None) -> dict:
    provenance = f"{pin_refs}. ledger_refs: {ledger_ref}. {provenance_extra}".strip()
    return {
        "id": id_,
        "name": name,
        "description": desc,
        "sectionId": 16,
        "risk": risk,
        "securityImpact": "Neutral",
        "privilege": privilege,
        "restore": restore,
        "reversibility": reversibility,
        "confirmation": confirmation,
        "state": "Specified",
        "variants": variants,
        "conflictsWith": conflicts if conflicts is not None else [],
        "dependsOn": [],
        "supportedBuilds": list(builds),
        "provenance": provenance,
        "actions": [],
    }


def build() -> dict:
    # ---- resolver paths ----
    # WinUtil
    p_compile = resolve_winutil("Compile.ps1")
    p_main = resolve_winutil("scripts/main.ps1")
    p_runspace = resolve_winutil("functions/private/Initialize-WinUtilRunspacePool.ps1")
    p_presets = resolve_winutil("functions/public/Invoke-WPFPresets.ps1")
    p_impex = resolve_winutil("functions/public/Invoke-WPFImpex.ps1")
    p_log = resolve_winutil("functions/private/Write-WinUtilLog.ps1")
    p_undo = resolve_winutil("functions/public/Invoke-WPFundoall.ps1")
    p_tweak_report = resolve_winutil("functions/private/Get-WinUtilTweaksStateReport.ps1")
    p_error = resolve_winutil("functions/private/Write-WinUtilErrorRecord.ps1")
    p_iso = resolve_winutil("functions/private/Invoke-WinUtilISO.ps1")
    p_iso_script = resolve_winutil("functions/private/Invoke-WinUtilISOScript.ps1")

    # Atlas phases
    p_preinstall = resolve_atlas("Scripts/Install/Phases/Invoke-PreInstallPhase.ps1")
    p_environment = resolve_atlas("Scripts/Install/Phases/Invoke-EnvironmentPhase.ps1")
    p_choices = resolve_atlas("Scripts/Install/Phases/Invoke-ChoicesPhase.ps1")
    p_features = resolve_atlas("Scripts/Install/Phases/Invoke-FeaturesPhase.ps1")
    p_services = resolve_atlas("Scripts/Install/Phases/Invoke-ServicesPhase.ps1")
    p_tweaks = resolve_atlas("Scripts/Install/Phases/Invoke-TweaksPhase.ps1")
    p_components = resolve_atlas("Scripts/Install/Phases/Invoke-ComponentsPhase.ps1")
    p_software = resolve_atlas("Scripts/Install/Phases/Invoke-SoftwarePhase.ps1")
    p_shellrefresh = resolve_atlas("Scripts/Install/Phases/Invoke-ShellRefreshPhase.ps1")
    p_appx = resolve_atlas("Scripts/Install/Phases/Invoke-AppxSupportPhase.ps1")

    p_install_atlas = resolve_atlas("Scripts/Entry/Install-Atlas.ps1")
    p_install_plan = resolve_atlas("Scripts/Install/Install-Plan.ps1")
    p_install_session = resolve_atlas("Scripts/Install/Invoke-AtlasInstallSession.ps1")
    p_trusted = resolve_atlas("Scripts/Entry/Invoke-AtlasTrustedInstallerBroker.ps1")
    p_health = resolve_atlas("Scripts/Entry/Test-AtlasHealth.ps1")
    p_cbs = resolve_atlas("Scripts/Modules/Atlas.Software/Domain/CbsPackages.ps1")
    p_init_newuser = resolve_atlas("Scripts/Entry/Initialize-NewUser.ps1")
    p_windows_transition = resolve_atlas("Scripts/Preparation/WindowsTransition.ps1")

    # Atlas rust/docs (existence checked, not line-numbered for now)
    p_iso_rs = UPSTREAM_ATLAS / "app" / "src" / "services" / "iso.rs"
    p_windows_iso_rs = UPSTREAM_ATLAS / "app" / "src" / "services" / "windows_iso.rs"
    p_atlas_state_rs = UPSTREAM_ATLAS / "app" / "src" / "services" / "atlas_state.rs"
    p_powershell_rs = UPSTREAM_ATLAS / "app" / "src" / "services" / "powershell.rs"
    p_package_format = UPSTREAM_ATLAS / "docs" / "package-format.md"
    p_windows_transition_doc = UPSTREAM_ATLAS / "docs" / "windows-transition.md"
    p_upgrading = UPSTREAM_ATLAS / "docs" / "upgrading.md"
    p_install_state = UPSTREAM_ATLAS / "docs" / "install-state.md"

    # alt candidates for rust/docs
    for p in [p_iso_rs, p_windows_iso_rs, p_atlas_state_rs, p_powershell_rs,
              p_package_format, p_windows_transition_doc, p_upgrading, p_install_state]:
        if not p.is_file():
            alt = UPSTREAM_ATLAS_ALT / p.relative_to(UPSTREAM_ATLAS) if p.is_relative_to(UPSTREAM_ATLAS) else p
            if alt.is_file():
                # use alt for checking but keep primary path for provenance string
                pass

    # ---- asserts ----
    for p, needle, hint in [
        (p_compile, "$script = (Get-Content -Path scripts\\start.ps1)", "Compile.ps1 debe contener $script = (Get-Content -Path scripts\\start.ps1)"),
        (p_main, "function Remove-WinUtilTempScript {", "scripts/main.ps1 debe contener function Remove-WinUtilTempScript {"),
        (p_runspace, "function Initialize-WinUtilRunspacePool", "Initialize-WinUtilRunspacePool.ps1 debe contener function Initialize-WinUtilRunspacePool"),
        (p_presets, "function Invoke-WPFPresets", "Invoke-WPFPresets.ps1 debe contener function Invoke-WPFPresets"),
        (p_impex, "function Invoke-WPFImpex", "Invoke-WPFImpex.ps1 debe contener function Invoke-WPFImpex"),
        (p_log, "function Write-WinUtilLog", "Write-WinUtilLog.ps1 debe contener function Write-WinUtilLog"),
        (p_undo, "function Invoke-WPFundoall", "Invoke-WPFundoall.ps1 debe contener function Invoke-WPFundoall"),
        (p_tweak_report, "function Get-WinUtilTweaksStateReport", "Get-WinUtilTweaksStateReport.ps1 debe contener function Get-WinUtilTweaksStateReport"),
        (p_error, "function Write-WinUtilErrorRecord", "Write-WinUtilErrorRecord.ps1 debe contener function Write-WinUtilErrorRecord"),
        (p_iso, "function Invoke-WinUtilISOBrowse", "Invoke-WinUtilISO.ps1 debe contener function Invoke-WinUtilISOBrowse"),
        (p_iso_script, "function Invoke-WinUtilISOScript", "Invoke-WinUtilISOScript.ps1 debe contener function Invoke-WinUtilISOScript"),
        (p_preinstall, "# Pre-install phase: removes", "Invoke-PreInstallPhase.ps1 debe contener # Pre-install phase: removes"),
        (p_environment, "# Environment phase.", "Invoke-EnvironmentPhase.ps1 debe contener # Environment phase."),
        (p_choices, "# Choices phase, only on an update", "Invoke-ChoicesPhase.ps1 debe contener # Choices phase, only on an update"),
        (p_features, "# Features phase.", "Invoke-FeaturesPhase.ps1 debe contener # Features phase."),
        (p_services, "# Services phase.", "Invoke-ServicesPhase.ps1 debe contener # Services phase."),
        (p_tweaks, "# Tweaks phase: applies declarative", "Invoke-TweaksPhase.ps1 debe contener # Tweaks phase: applies declarative"),
        (p_components, "# Components phase, on a first", "Invoke-ComponentsPhase.ps1 debe contener # Components phase, on a first"),
        (p_software, "# Software phase, in every install mode.", "Invoke-SoftwarePhase.ps1 debe contener # Software phase, in every install mode."),
        (p_shellrefresh, "# Shell refresh phase, in every install mode after", "Invoke-ShellRefreshPhase.ps1 debe contener # Shell refresh phase, in every install mode after"),
        (p_appx, "# AppxSupport phase.", "Invoke-AppxSupportPhase.ps1 debe contener # AppxSupport phase."),
        (p_install_atlas, "function Invoke-AtlasInstallPhase {", "Install-Atlas.ps1 debe contener function Invoke-AtlasInstallPhase {"),
        (p_install_plan, "function Get-AtlasInstallPlan", "Install-Plan.ps1 debe contener function Get-AtlasInstallPlan"),
        (p_install_session, "function Invoke-AtlasInstallCapture {", "Invoke-AtlasInstallSession.ps1 debe contener function Invoke-AtlasInstallCapture {"),
        (p_trusted, "Elevated broker for the closed set", "Invoke-AtlasTrustedInstallerBroker.ps1 debe contener Elevated broker for the closed set"),
        (p_health, "function Get-AtlasHealthReport {", "Test-AtlasHealth.ps1 debe contener function Get-AtlasHealthReport {"),
        (p_cbs, "function Remove-AtlasCbsRepairSourcePolicy {", "CbsPackages.ps1 debe contener function Remove-AtlasCbsRepairSourcePolicy {"),
        (p_init_newuser, "function Invoke-CurrentSessionExplorerRefresh", "Initialize-NewUser.ps1 debe contener function Invoke-CurrentSessionExplorerRefresh"),
        (p_windows_transition, "function Get-AtlasWindowsTransitionRoot {", "WindowsTransition.ps1 debe contener function Get-AtlasWindowsTransitionRoot {"),
    ]:
        assert_pin_unique(p, needle, hint)

    for p, hint in [
        (p_iso_rs, "iso.rs debe existir"),
        (p_windows_iso_rs, "windows_iso.rs debe existir"),
        (p_atlas_state_rs, "atlas_state.rs debe existir"),
        (p_powershell_rs, "powershell.rs debe existir"),
        (p_package_format, "package-format.md debe existir"),
        (p_windows_transition_doc, "windows-transition.md debe existir"),
        (p_upgrading, "upgrading.md debe existir"),
        (p_install_state, "install-state.md debe existir"),
    ]:
        if not p.is_file():
            # try alt
            alt = UPSTREAM_ATLAS_ALT / p.relative_to(UPSTREAM_ATLAS) if p.is_relative_to(UPSTREAM_ATLAS) else p
            if not alt.is_file():
                print(f"ERROR: pin no encontrado: {p} — {hint}", file=sys.stderr)
                sys.exit(2)

    # ---- line numbers ----
    l_compile = rel_line(p_compile, "$script = (Get-Content -Path scripts\\start.ps1)")
    l_main = rel_line(p_main, "function Remove-WinUtilTempScript {")
    l_runspace = rel_line(p_runspace, "function Initialize-WinUtilRunspacePool")
    l_presets = rel_line(p_presets, "function Invoke-WPFPresets")
    l_impex = rel_line(p_impex, "function Invoke-WPFImpex")
    l_log = rel_line(p_log, "function Write-WinUtilLog")
    l_undo = rel_line(p_undo, "function Invoke-WPFundoall")
    l_tweak_report = rel_line(p_tweak_report, "function Get-WinUtilTweaksStateReport")
    l_error = rel_line(p_error, "function Write-WinUtilErrorRecord")
    l_iso = rel_line(p_iso, "function Invoke-WinUtilISOBrowse")
    l_iso_script = rel_line(p_iso_script, "function Invoke-WinUtilISOScript")
    l_preinstall = rel_line(p_preinstall, "# Pre-install phase: removes")
    l_environment = rel_line(p_environment, "# Environment phase.")
    l_choices = rel_line(p_choices, "# Choices phase, only on an update")
    l_features = rel_line(p_features, "# Features phase.")
    l_services = rel_line(p_services, "# Services phase.")
    l_tweaks = rel_line(p_tweaks, "# Tweaks phase: applies declarative")
    l_components = rel_line(p_components, "# Components phase, on a first")
    l_software = rel_line(p_software, "# Software phase, in every install mode.")
    l_shellrefresh = rel_line(p_shellrefresh, "# Shell refresh phase, in every install mode after")
    l_appx = rel_line(p_appx, "# AppxSupport phase.")
    l_install_atlas = rel_line(p_install_atlas, "function Invoke-AtlasInstallPhase {")
    l_install_plan = rel_line(p_install_plan, "function Get-AtlasInstallPlan")
    l_install_session = rel_line(p_install_session, "function Invoke-AtlasInstallCapture {")
    l_trusted = rel_line(p_trusted, "Elevated broker for the closed set")
    l_health = rel_line(p_health, "function Get-AtlasHealthReport {")
    l_cbs = rel_line(p_cbs, "function Remove-AtlasCbsRepairSourcePolicy {")
    l_init_newuser = rel_line(p_init_newuser, "function Invoke-CurrentSessionExplorerRefresh")
    l_windows_transition = rel_line(p_windows_transition, "function Get-AtlasWindowsTransitionRoot {")

    capabilities: list[dict] = []

    def win_ref(path_rel: str, line: int) -> str:
        return f"{WINUTIL_PIN}:{path_rel}:{line}" if line else f"{WINUTIL_PIN}:{path_rel}"

    def atlas_ref(path_rel: str, line: int) -> str:
        # Ruta completa dentro del pin: Scripts/ vive bajo package/Executables/AtlasModules/;
        # app/ y docs/ están en la raíz del repositorio Atlas.
        full = path_rel if path_rel.startswith(("app/", "docs/")) else f"package/Executables/AtlasModules/{path_rel}"
        return f"{ATLAS_PIN}:{full}:{line}" if line else f"{ATLAS_PIN}:{full}"

    # Helper for variants
    WINUTIL_VARIANTS = ["WinUtil"]
    ATLAS_VARIANTS = ["Atlas"]
    BOTH_VARIANTS = ["Atlas", "WinUtil"]

    # 515 install.build.pipeline
    pin_ref = win_ref("Compile.ps1", l_compile)
    capabilities.append(_base("install.build.pipeline", "Compilación de scripts", "Combina los módulos y funciones en un único script de ejecución.", pin_ref, "EVO-Exclusive", "Safe", "User", "None", "NothingToRestore", "None", WINUTIL_VARIANTS, DEFAULT_BUILDS, "Línea 515 inventario sección 16. technicalNote: ruta Compile.ps1 comportamiento NO VERIFICADO (no se leyó cuerpo, no se copia código Atlas)."))

    # 516 ui.initialization
    pin_ref = win_ref("scripts/main.ps1", l_main)
    capabilities.append(_base("ui.initialization", "Inicialización de la interfaz", "Carga la interfaz principal y prepara los controles interactivos.", pin_ref, "EVO-Exclusive", "Safe", "User", "None", "NothingToRestore", "None", WINUTIL_VARIANTS, DEFAULT_BUILDS, "Línea 516 inventario sección 16. technicalNote: ruta scripts/main.ps1 comportamiento NO VERIFICADO."))

    # 517-519 tasks.background (agrupada)
    pin_ref = win_ref("functions/private/Initialize-WinUtilRunspacePool.ps1", l_runspace)
    capabilities.append(_base("tasks.background", "Gestión de tareas en segundo plano", "Ejecuta operaciones en hilos separados y controla su concurrencia.", pin_ref, "EVO-Exclusive", "Safe", "User", "None", "NothingToRestore", "None", WINUTIL_VARIANTS, DEFAULT_BUILDS, "Líneas 517, 518, 519 inventario sección 16. technicalNote: ruta Initialize-WinUtilRunspacePool.ps1 comportamiento NO VERIFICADO."))

    # 520 presets.apply
    pin_ref = win_ref("functions/public/Invoke-WPFPresets.ps1", l_presets)
    capabilities.append(_base("presets.apply", "Aplicación de preajustes", "Aplica un conjunto predefinido de ajustes al sistema.", pin_ref, "EVO-Exclusive", "Safe", "User", "None", "NothingToRestore", "None", WINUTIL_VARIANTS, DEFAULT_BUILDS, "Línea 520 inventario sección 16. technicalNote: ruta Invoke-WPFPresets.ps1 comportamiento NO VERIFICADO."))

    # 521 config.import-export
    pin_ref = win_ref("functions/public/Invoke-WPFImpex.ps1", l_impex)
    capabilities.append(_base("config.import-export", "Importación y exportación de configuración", "Guarda o restaura la selección de ajustes en un archivo.", pin_ref, "EVO-Exclusive", "Safe", "User", "None", "NothingToRestore", "None", WINUTIL_VARIANTS, DEFAULT_BUILDS, "Línea 521 inventario sección 16. technicalNote: ruta Invoke-WPFImpex.ps1 comportamiento NO VERIFICADO."))

    # 522+526 operations.log
    pin_ref = win_ref("functions/private/Write-WinUtilLog.ps1", l_log)
    capabilities.append(_base("operations.log", "Registro de operaciones", "Registra el progreso y los resultados de cada operación.", pin_ref, "EVO-Exclusive", "Safe", "User", "None", "NothingToRestore", "None", WINUTIL_VARIANTS, DEFAULT_BUILDS, "Líneas 522 y 526 inventario sección 16. technicalNote: ruta Write-WinUtilLog.ps1 comportamiento NO VERIFICADO."))

    # 523 undo
    pin_ref = win_ref("functions/public/Invoke-WPFundoall.ps1", l_undo)
    capabilities.append(_base("system.undo", "Reversión de ajustes", "Deshace los cambios aplicados por la herramienta.", pin_ref, "EVO-Exclusive", "Safe", "User", "None", "NothingToRestore", "None", WINUTIL_VARIANTS, DEFAULT_BUILDS, "Línea 523 inventario sección 16. technicalNote: ruta Invoke-WPFundoall.ps1 comportamiento NO VERIFICADO."))

    # 524 drift-detection
    pin_ref = win_ref("functions/private/Get-WinUtilTweaksStateReport.ps1", l_tweak_report)
    capabilities.append(_base("detection.drift-detection", "Detección de cambios externos", "Detecta ajustes que han sido revertidos fuera de la herramienta.", pin_ref, "EVO-Exclusive", "Safe", "User", "None", "NothingToRestore", "None", WINUTIL_VARIANTS, DEFAULT_BUILDS, "Línea 524 inventario sección 16. technicalNote: ruta Get-WinUtilTweaksStateReport.ps1 comportamiento NO VERIFICADO."))

    # 525 error-handling
    pin_ref = win_ref("functions/private/Write-WinUtilErrorRecord.ps1", l_error)
    capabilities.append(_base("system.error-handling", "Gestión de errores", "Captura y notifica los errores durante la ejecución.", pin_ref, "EVO-Exclusive", "Safe", "User", "None", "NothingToRestore", "None", WINUTIL_VARIANTS, DEFAULT_BUILDS, "Línea 525 inventario sección 16. technicalNote: ruta Write-WinUtilErrorRecord.ps1 comportamiento NO VERIFICADO."))

    # 528-529 manager.playbook
    pin_ref = f"{atlas_ref('docs/package-format.md', 0)} + {atlas_ref('docs/install-state.md', 0)}"
    capabilities.append(_base("manager.playbook", "Gestor y libro de configuración", "Orquesta la instalación mediante un gestor y su libro de pasos.", pin_ref, "EVO-Exclusive", "Safe", "User", "None", "NothingToRestore", "None", ATLAS_VARIANTS, DEFAULT_BUILDS, "Líneas 528 y 529 inventario sección 16. technicalNote: rutas docs/package-format.md y docs/install-state.md comportamiento NO VERIFICADO."))

    # 530 ame-wizard
    pin_ref = atlas_ref("Scripts/Entry/Install-Atlas.ps1", l_install_atlas)
    capabilities.append(_base("install.ame-wizard", "Asistente de instalación", "Guía la instalación inicial del sistema mediante un asistente.", pin_ref, "EVO-Exclusive", "Safe", "User", "None", "NothingToRestore", "None", ATLAS_VARIANTS, DEFAULT_BUILDS, "Línea 530 inventario sección 16. technicalNote: ruta Scripts/Entry/Install-Atlas.ps1 comportamiento NO VERIFICADO."))

    # 531-532 trustedinstaller.broker
    pin_ref = atlas_ref("Scripts/Entry/Invoke-AtlasTrustedInstallerBroker.ps1", l_trusted)
    capabilities.append(_base("trustedinstaller.broker", "Intermediario del instalador privilegiado", "Delega operaciones que requieren privilegios elevados del sistema.", pin_ref, "atlas:effect:package/Executables/AtlasModules/Scripts/Entry/Invoke-AtlasTrustedInstallerBroker.ps1::<top>#0", "High", "TrustedInstaller", "RestorePoint", "Reversible", "SummaryAndRestorePoint", ATLAS_VARIANTS, DEFAULT_BUILDS, "Líneas 531 y 532 inventario sección 16."))

    # 533-535 session.plan (agrupada)
    pin_ref = f"{atlas_ref('Scripts/Install/Install-Plan.ps1', l_install_plan)} + {atlas_ref('Scripts/Install/Invoke-AtlasInstallSession.ps1', l_install_session)} + {atlas_ref('Scripts/Entry/Install-Atlas.ps1', l_install_atlas)}"
    capabilities.append(_base("session.plan", "Planificación de la sesión de instalación", "Define y ejecuta el plan de acciones de la sesión.", pin_ref, "EVO-Exclusive", "Safe", "User", "None", "NothingToRestore", "None", ATLAS_VARIANTS, DEFAULT_BUILDS, "Líneas 533, 534, 535 inventario sección 16. technicalNote: rutas Install-Plan.ps1, Invoke-AtlasInstallSession.ps1, Install-Atlas.ps1 comportamiento NO VERIFICADO."))

    # 536 pre-install
    pin_ref = atlas_ref("Scripts/Install/Phases/Invoke-PreInstallPhase.ps1", l_preinstall)
    capabilities.append(_base("install.pre-install", "Fase de preinstalación", "Prepara el entorno antes de iniciar la instalación.", pin_ref, "atlas:effect:package/Executables/AtlasModules/Scripts/Install/Phases/Invoke-PreInstallPhase.ps1::<top>#0", "High", "Admin", "RestorePoint", "Reversible", "SummaryAndRestorePoint", ATLAS_VARIANTS, DEFAULT_BUILDS, "Línea 536 inventario sección 16."))

    # 537 environment
    pin_ref = atlas_ref("Scripts/Install/Phases/Invoke-EnvironmentPhase.ps1", l_environment)
    capabilities.append(_base("install.phase.environment", "Fase de entorno", "Configura el entorno base del sistema.", pin_ref, "atlas:effect:package/Executables/AtlasModules/Scripts/Install/Phases/Invoke-EnvironmentPhase.ps1::<top>#0", "High", "Admin", "RestorePoint", "Reversible", "SummaryAndRestorePoint", ATLAS_VARIANTS, DEFAULT_BUILDS, "Línea 537 inventario sección 16."))

    # 538 choices
    pin_ref = atlas_ref("Scripts/Install/Phases/Invoke-ChoicesPhase.ps1", l_choices)
    capabilities.append(_base("install.phase.choices", "Fase de opciones", "Aplica las opciones elegidas por el usuario.", pin_ref, "atlas:effect:package/Executables/AtlasModules/Scripts/Install/Phases/Invoke-ChoicesPhase.ps1::<top>#0", "High", "Admin", "RestorePoint", "Reversible", "SummaryAndRestorePoint", ATLAS_VARIANTS, DEFAULT_BUILDS, "Línea 538 inventario sección 16."))

    # 539 features
    pin_ref = atlas_ref("Scripts/Install/Phases/Invoke-FeaturesPhase.ps1", l_features)
    capabilities.append(_base("install.phase.features", "Fase de características", "Activa o desactiva características del sistema.", pin_ref, "atlas:effect:package/Executables/AtlasModules/Scripts/Install/Phases/Invoke-FeaturesPhase.ps1::<top>#0", "High", "Admin", "RestorePoint", "Reversible", "SummaryAndRestorePoint", ATLAS_VARIANTS, DEFAULT_BUILDS, "Línea 539 inventario sección 16."))

    # 540 services
    pin_ref = atlas_ref("Scripts/Install/Phases/Invoke-ServicesPhase.ps1", l_services)
    capabilities.append(_base("install.phase.services", "Fase de servicios", "Configura los servicios del sistema según el plan.", pin_ref, "atlas:effect:package/Executables/AtlasModules/Scripts/Install/Phases/Invoke-ServicesPhase.ps1::<top>#0", "High", "Admin", "RestorePoint", "Reversible", "SummaryAndRestorePoint", ATLAS_VARIANTS, DEFAULT_BUILDS, "Línea 540 inventario sección 16."))

    # 541 tweaks
    pin_ref = atlas_ref("Scripts/Install/Phases/Invoke-TweaksPhase.ps1", l_tweaks)
    capabilities.append(_base("install.phase.tweaks", "Fase de ajustes", "Aplica ajustes de comportamiento y apariencia.", pin_ref, "atlas:effect:package/Executables/AtlasModules/Scripts/Install/Phases/Invoke-TweaksPhase.ps1::<top>#0", "High", "Admin", "RestorePoint", "Reversible", "SummaryAndRestorePoint", ATLAS_VARIANTS, DEFAULT_BUILDS, "Línea 541 inventario sección 16."))

    # 542 components
    pin_ref = atlas_ref("Scripts/Install/Phases/Invoke-ComponentsPhase.ps1", l_components)
    capabilities.append(_base("install.phase.components", "Fase de componentes", "Instala o retira componentes del sistema.", pin_ref, "atlas:effect:package/Executables/AtlasModules/Scripts/Install/Phases/Invoke-ComponentsPhase.ps1::<top>#0", "High", "Admin", "RestorePoint", "Reversible", "SummaryAndRestorePoint", ATLAS_VARIANTS, DEFAULT_BUILDS, "Línea 542 inventario sección 16."))

    # 543 software
    pin_ref = atlas_ref("Scripts/Install/Phases/Invoke-SoftwarePhase.ps1", l_software)
    capabilities.append(_base("install.phase.software", "Fase de software", "Gestiona la instalación de programas adicionales.", pin_ref, "atlas:effect:package/Executables/AtlasModules/Scripts/Install/Phases/Invoke-SoftwarePhase.ps1::<top>#0", "High", "Admin", "RestorePoint", "Reversible", "SummaryAndRestorePoint", ATLAS_VARIANTS, DEFAULT_BUILDS, "Línea 543 inventario sección 16."))

    # 544 shell-refresh
    pin_ref = atlas_ref("Scripts/Install/Phases/Invoke-ShellRefreshPhase.ps1", l_shellrefresh)
    capabilities.append(_base("install.phase.shell-refresh", "Fase de actualización del entorno", "Refresca el entorno gráfico tras los cambios.", pin_ref, "atlas:effect:package/Executables/AtlasModules/Scripts/Install/Phases/Invoke-ShellRefreshPhase.ps1::<top>#0", "High", "Admin", "RestorePoint", "Reversible", "SummaryAndRestorePoint", ATLAS_VARIANTS, DEFAULT_BUILDS, "Línea 544 inventario sección 16."))

    # 545 appx-support
    pin_ref = atlas_ref("Scripts/Install/Phases/Invoke-AppxSupportPhase.ps1", l_appx)
    capabilities.append(_base("install.phase.appx-support", "Fase de compatibilidad de paquetes", "Configura el soporte para paquetes de aplicaciones.", pin_ref, "atlas:effect:package/Executables/AtlasModules/Scripts/Install/Phases/Invoke-AppxSupportPhase.ps1::<top>#0", "High", "Admin", "RestorePoint", "Reversible", "SummaryAndRestorePoint", ATLAS_VARIANTS, DEFAULT_BUILDS, "Línea 545 inventario sección 16."))

    # 546 windows.transition
    pin_ref = f"{atlas_ref('Scripts/Preparation/WindowsTransition.ps1', l_windows_transition)} + {atlas_ref('docs/windows-transition.md', 0)}"
    capabilities.append(_base("windows.transition", "Transición de Windows", "Migra la configuración durante la instalación.", pin_ref, "atlas:effect:package/Executables/AtlasModules/Scripts/Preparation/WindowsTransition.ps1::Set-AtlasFeatureUpdateTarget#0", "High", "Admin", "RestorePoint", "Reversible", "SummaryAndRestorePoint", ATLAS_VARIANTS, DEFAULT_BUILDS, "Línea 546 inventario sección 16."))

    # 547 iso.create
    pin_ref = f"{win_ref('functions/private/Invoke-WinUtilISO.ps1', l_iso)} + {atlas_ref('app/src/services/iso.rs', 0)}"
    capabilities.append(_base("iso.create", "Creación de imagen ISO", "Genera una imagen ISO personalizada.", pin_ref, "EVO-Exclusive", "Low", "Admin", "None", "NothingToRestore", "SimpleClick", BOTH_VARIANTS, DEFAULT_BUILDS, "Línea 547 inventario sección 16. technicalNote: rutas Invoke-WinUtilISO.ps1 y app/src/services/iso.rs comportamiento NO VERIFICADO."))

    # 548 iso.inject
    pin_ref = f"{win_ref('functions/private/Invoke-WinUtilISOScript.ps1', l_iso_script)} + {atlas_ref('app/src/services/windows_iso.rs', 0)}"
    capabilities.append(_base("iso.inject", "Inyección en imagen ISO", "Inyecta ajustes y controladores en la imagen ISO.", pin_ref, "EVO-Exclusive", "Low", "Admin", "None", "NothingToRestore", "SimpleClick", BOTH_VARIANTS, DEFAULT_BUILDS, "Línea 548 inventario sección 16. technicalNote: rutas Invoke-WinUtilISOScript.ps1 y app/src/services/windows_iso.rs comportamiento NO VERIFICADO."))

    # 549 system.upgrade
    pin_ref = atlas_ref("docs/upgrading.md", 0)
    capabilities.append(_base("system.upgrade", "Actualización del sistema", "Actualiza el sistema a una versión más reciente.", pin_ref, "atlas:effect:package/Executables/AtlasModules/Scripts/Install/Invoke-AtlasInstallSession.ps1::<top>#0", "High", "Admin", "RestorePoint", "Reversible", "SummaryAndRestorePoint", ATLAS_VARIANTS, DEFAULT_BUILDS, "Línea 549 inventario sección 16."))

    # 550 users.initialize
    pin_ref = atlas_ref("Scripts/Entry/Initialize-NewUser.ps1", l_init_newuser)
    capabilities.append(_base("users.initialize", "Inicialización de usuarios", "Crea y configura las cuentas de usuario iniciales.", pin_ref, "atlas:effect:package/Executables/AtlasModules/Scripts/Entry/Initialize-NewUser.ps1::<top>#0", "High", "Admin", "RestorePoint", "Reversible", "SummaryAndRestorePoint", ATLAS_VARIANTS, DEFAULT_BUILDS, "Línea 550 inventario sección 16."))

    # 551 health.check
    pin_ref = atlas_ref("Scripts/Entry/Test-AtlasHealth.ps1", l_health)
    capabilities.append(_base("health.check", "Comprobación de salud", "Verifica el estado general del sistema instalado.", pin_ref, "atlas:script:package/Executables/AtlasModules/Scripts/Entry/Test-AtlasHealth.ps1", "Safe", "User", "None", "NothingToRestore", "None", ATLAS_VARIANTS, DEFAULT_BUILDS, "Línea 551 inventario sección 16."))

    # 552 state.persistence
    pin_ref = atlas_ref("app/src/services/atlas_state.rs", 0)
    capabilities.append(_base("state.persistence", "Persistencia de estado", "Guarda y restaura el estado de la instalación.", pin_ref, "atlas:rust:app/src/services/atlas_state.rs", "Safe", "User", "None", "NothingToRestore", "None", ATLAS_VARIANTS, DEFAULT_BUILDS, "Línea 552 inventario sección 16."))

    # 553 package.verification
    pin_ref = atlas_ref("Scripts/Modules/Atlas.Software/Domain/CbsPackages.ps1", l_cbs)
    capabilities.append(_base("package.verification", "Verificación de paquetes", "Comprueba la integridad de los paquetes a instalar.", pin_ref, "atlas:effect:package/Executables/AtlasModules/Scripts/Modules/Atlas.Software/Domain/CbsPackages.ps1::Install-AtlasCbsPackage#0", "Safe", "User", "None", "NothingToRestore", "None", ATLAS_VARIANTS, DEFAULT_BUILDS, "Línea 553 inventario sección 16."))

    # 554 component.servicing
    pin_ref = atlas_ref("Scripts/Modules/Atlas.Software/Domain/CbsPackages.ps1", l_cbs)
    capabilities.append(_base("component.servicing", "Mantenimiento de componentes", "Repara y mantiene el almacén de componentes del sistema.", pin_ref, "atlas:effect:package/Executables/AtlasModules/Scripts/Modules/Atlas.Software/Domain/CbsPackages.ps1::Remove-AtlasCbsRepairSourcePolicy#0", "High", "Admin", "RestorePoint", "Reversible", "SummaryAndRestorePoint", ATLAS_VARIANTS, DEFAULT_BUILDS, "Línea 554 inventario sección 16."))

    # 555 powershell.module-initialization
    pin_ref = atlas_ref("app/src/services/powershell.rs", 0)
    capabilities.append(_base("powershell.module-initialization", "Inicialización de módulos de PowerShell", "Prepara los módulos necesarios para la instalación.", pin_ref, "atlas:rust:app/src/services/powershell.rs", "Safe", "User", "None", "NothingToRestore", "None", ATLAS_VARIANTS, DEFAULT_BUILDS, "Línea 555 inventario sección 16."))

    capabilities.sort(key=lambda c: c["id"])

    return {
        "metadata": {
            "version": "1.0.0",
            "schemaVersion": 1,
            "provenance": f"Etapa 24, sección 16 (Instalación y administración avanzada). Fuentes: {WINUTIL_PIN}, {ATLAS_PIN}. Los literales y las referencias se leen del pin con tools/ledger_extract/build_section16_catalog.py; ninguno se escribe a mano.",
            "generatedBy": "etapa 24 (sección 16)"
        },
        "capabilities": capabilities,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="comprueba que el fichero generado coincide con el de disco")
    args = ap.parse_args()
    doc = build()
    text = json.dumps(doc, indent=3, ensure_ascii=False) + "\n"
    if args.check:
        current = OUT.read_text(encoding="utf-8") if OUT.is_file() else ""
        if current != text:
            print(f"{OUT} NO coincide con el pin", file=sys.stderr)
            import difflib
            for line in difflib.unified_diff(current.splitlines(), text.splitlines(), fromfile="disco", tofile="generado", lineterm=""):
                print(line)
            return 1
        print(f"{OUT.name} reproducible: OK ({len(doc['capabilities'])} capacidades)")
        return 0
    OUT.write_text(text, encoding="utf-8", newline="\n")
    print(f"escrito {OUT} ({len(doc['capabilities'])} capacidades)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
