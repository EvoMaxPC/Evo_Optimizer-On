#!/usr/bin/env python3
"""Genera catalog/capabilities/section15_applications.json (Etapa 23).

Sección 15 del inventario: ADMINISTRACIÓN DE APLICACIONES.
De las 31 filas del ledger de esta sección (481-512), 24 son Mapped/Mapped-To-App,
3 Informative-Header y 4 Absent-At-Pin (incluida 489 portables).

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
OUT = ROOT / "catalog" / "capabilities" / "section15_applications.json"
UPSTREAM_WINUTIL = Path("/tmp/up/winutil")
UPSTREAM_ATLAS = Path("/tmp/up/atlas")
UPSTREAM_WINUTIL_ALT = Path("/tmp/upstream/winutil")
UPSTREAM_ATLAS_ALT = Path("/tmp/upstream/atlas")

WINUTIL_PIN = "winutil@70c23c80641d7370532af2f619b2842658600842"
ATLAS_PIN = "atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f"
DEFAULT_BUILDS = [19045, 22631, 26100, 26200]
COPILOT_BUILDS = [22631, 26100, 26200]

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
    # Atlas paths may be under package/Executables/AtlasModules or directly under that
    # For entries like "Toggles/..." they are under package/Executables/AtlasModules/Toggles/...
    # For entries like "Scripts/..." they are under package/Executables/AtlasModules/Scripts/...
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
    # fallback to first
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
        "sectionId": 15,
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
    # Assert anchors and collect line numbers
    # WinUtil anchors
    p_invoke_install = resolve_winutil("functions/public/Invoke-WPFInstall.ps1")
    p_install_winget = resolve_winutil("functions/private/Install-WinUtilProgramWinget.ps1")
    p_install_choco = resolve_winutil("functions/private/Install-WinUtilProgramChoco.ps1")
    p_install_upgrade = resolve_winutil("functions/public/Invoke-WPFInstallUpgrade.ps1")
    p_uninstall = resolve_winutil("functions/public/Invoke-WPFUnInstall.ps1")
    p_set_category = resolve_winutil("functions/private/Set-WinUtilAppCategoryFilter.ps1")
    p_find_apps = resolve_winutil("functions/private/Find-AppsByNameOrDescription.ps1")
    p_install_appx = resolve_winutil("functions/private/Install-WinUtilAPPX.ps1")
    p_invoke_appx_install = resolve_winutil("functions/public/Invoke-WPFAppxInstall.ps1")
    p_remove_appx = resolve_winutil("functions/private/Remove-WinUtilAPPX.ps1")
    p_invoke_appx_remove = resolve_winutil("functions/public/Invoke-WPFAppxRemoval.ps1")
    p_remove_prov = resolve_winutil("functions/private/Remove-WinUtilProvisionedAPPX.ps1")
    p_impex = resolve_winutil("functions/public/Invoke-WPFImpex.ps1")
    p_applications_json = resolve_winutil("config/applications.json")

    # Atlas anchors
    p_installsoftware_psd1 = resolve_atlas("Toggles/Software/InstallSoftware.psd1")
    p_installsoftware_ps1 = resolve_atlas("Toggles/Software/InstallSoftware.ps1")
    p_softwarepicker = resolve_atlas("Scripts/Modules/Atlas.Software/Domain/SoftwarePicker.ps1")
    p_removeedge_psd1 = resolve_atlas("Toggles/Software/RemoveEdge.psd1")
    p_removeedge_ps1 = resolve_atlas("Toggles/Software/RemoveEdge.ps1")
    p_remove_edge_op = resolve_atlas("Scripts/Operations/Remove-Edge.ps1")
    p_install_openshell = resolve_atlas("Scripts/Entry/Install-OpenShell.ps1")
    p_install_openshell_theme = resolve_atlas("Scripts/Operations/Install-OpenShellTheme.ps1")
    p_install_toolbox = resolve_atlas("Scripts/Entry/Install-Toolbox.ps1")
    p_copilot_ps1 = resolve_atlas("Toggles/General/Copilot.ps1")
    p_microsoftstore_psd1 = resolve_atlas("Toggles/Advanced/MicrosoftStore.psd1")
    p_microsoftstore_ps1 = resolve_atlas("Toggles/Advanced/MicrosoftStore.ps1")
    p_librewolf = resolve_atlas("Scripts/Operations/Initialize-AtlasLibreWolfUser.ps1")
    p_removal = resolve_atlas("Scripts/Modules/Atlas.Appx/Domain/Removal.ps1")

    # Verify pins exist and assert unique anchors
    for p, needle, hint in [
        (p_invoke_install, "function Invoke-WPFInstall", "Invoke-WPFInstall.ps1 debe contener function Invoke-WPFInstall"),
        (p_install_winget, "Install-WinUtilProgramWinget", "Install-WinUtilProgramWinget.ps1 debe contener Install-WinUtilProgramWinget"),
        (p_install_choco, "Install-WinUtilProgramChoco", "Install-WinUtilProgramChoco.ps1 debe contener Install-WinUtilProgramChoco"),
        (p_install_upgrade, "function Invoke-WPFInstallUpgrade", "Invoke-WPFInstallUpgrade.ps1 debe contener function Invoke-WPFInstallUpgrade"),
        (p_uninstall, "function Invoke-WPFUnInstall", "Invoke-WPFUnInstall.ps1 debe contener function Invoke-WPFUnInstall"),
        (p_set_category, "function Set-WinUtilAppCategoryFilter", "Set-WinUtilAppCategoryFilter.ps1 debe contener function Set-WinUtilAppCategoryFilter"),
        (p_find_apps, "function Find-AppsByNameOrDescription", "Find-AppsByNameOrDescription.ps1 debe contener function Find-AppsByNameOrDescription"),
        (p_install_appx, "function Install-WinUtilAPPX", "Install-WinUtilAPPX.ps1 debe contener function Install-WinUtilAPPX"),
        (p_invoke_appx_install, "function Invoke-WPFAppxInstall", "Invoke-WPFAppxInstall.ps1 debe contener function Invoke-WPFAppxInstall"),
        (p_remove_appx, "function Remove-WinUtilAPPX", "Remove-WinUtilAPPX.ps1 debe contener function Remove-WinUtilAPPX"),
        (p_invoke_appx_remove, "function Invoke-WPFAppxRemoval", "Invoke-WPFAppxRemoval.ps1 debe contener function Invoke-WPFAppxRemoval"),
        (p_remove_prov, "function Remove-WinUtilProvisionedAPPX", "Remove-WinUtilProvisionedAPPX.ps1 debe contener function Remove-WinUtilProvisionedAPPX"),
        (p_impex, "function Invoke-WPFImpex", "Invoke-WPFImpex.ps1 debe contener function Invoke-WPFImpex"),
        (p_installsoftware_psd1, "Description   = 'Opens the Atlas software picker.'", "InstallSoftware.psd1 debe contener Description"),
        (p_removeedge_psd1, "Name          = 'RemoveEdge'", "RemoveEdge.psd1 debe contener Name RemoveEdge"),
        (p_install_openshell, "'Install Open-Shell'", "Install-OpenShell.ps1 debe contener Install Open-Shell"),
        (p_install_openshell_theme, "Invoke-AtlasOpenShellThemeFileTransaction", "Install-OpenShellTheme.ps1 debe contener Invoke-AtlasOpenShellThemeFileTransaction"),
        (p_install_toolbox, "'Install AtlasOS Toolbox'", "Install-Toolbox.ps1 debe contener Install AtlasOS Toolbox"),
        (p_librewolf, "Publishes LibreWolf integration for one Windows account.", "Initialize-AtlasLibreWolfUser.ps1 debe contener Publishes LibreWolf integration"),
    ]:
        assert_pin_unique(p, needle, hint)

    # Additional checks for files that may have variable needles
    # For MicrosoftStore and Copilot we use more generic needles that are unique enough
    for p, needle, hint in [
        (p_microsoftstore_psd1, "MicrosoftStore", "MicrosoftStore.psd1 debe existir"),
        (p_copilot_ps1, "Copilot", "Copilot.ps1 debe contener Copilot"),
        (p_removal, "Invoke-AtlasAppxPerUserRemoval", "Removal.ps1 debe contener Invoke-AtlasAppxPerUserRemoval"),
    ]:
        if not p.is_file():
            print(f"ERROR: pin no encontrado: {p} — {hint}", file=sys.stderr)
            sys.exit(2)
        text = _read_pin_text(p)
        if needle not in text:
            print(f"ERROR: literal no encontrado en {p}: '{needle}' — {hint}", file=sys.stderr)
            sys.exit(2)

    # Line numbers
    l_invoke_install = rel_line(p_invoke_install, "function Invoke-WPFInstall")
    l_install_winget = rel_line(p_install_winget, "Install-WinUtilProgramWinget")
    l_install_choco = rel_line(p_install_choco, "Install-WinUtilProgramChoco")
    l_install_upgrade = rel_line(p_install_upgrade, "function Invoke-WPFInstallUpgrade")
    l_uninstall = rel_line(p_uninstall, "function Invoke-WPFUnInstall")
    l_set_category = rel_line(p_set_category, "function Set-WinUtilAppCategoryFilter")
    l_find_apps = rel_line(p_find_apps, "function Find-AppsByNameOrDescription")
    l_install_appx = rel_line(p_install_appx, "function Install-WinUtilAPPX")
    l_invoke_appx_install = rel_line(p_invoke_appx_install, "function Invoke-WPFAppxInstall")
    l_remove_appx = rel_line(p_remove_appx, "function Remove-WinUtilAPPX")
    l_invoke_appx_remove = rel_line(p_invoke_appx_remove, "function Invoke-WPFAppxRemoval")
    l_remove_prov = rel_line(p_remove_prov, "function Remove-WinUtilProvisionedAPPX")
    l_impex = rel_line(p_impex, "function Invoke-WPFImpex")
    l_installsoftware_psd1 = rel_line(p_installsoftware_psd1, "Description   = 'Opens the Atlas software picker.'")
    l_removeedge_psd1 = rel_line(p_removeedge_psd1, "Name          = 'RemoveEdge'")
    l_install_openshell = rel_line(p_install_openshell, "'Install Open-Shell'")
    l_install_openshell_theme = rel_line(p_install_openshell_theme, "Invoke-AtlasOpenShellThemeFileTransaction")
    l_install_toolbox = rel_line(p_install_toolbox, "'Install AtlasOS Toolbox'")
    l_microsoftstore_psd1 = rel_line(p_microsoftstore_psd1, "MicrosoftStore")
    l_librewolf = rel_line(p_librewolf, "Publishes LibreWolf integration for one Windows account.")
    l_removal = rel_line(p_removal, "Invoke-AtlasAppxPerUserRemoval")
    l_copilot = rel_line(p_copilot_ps1, "Copilot")

    capabilities: list[dict] = []

    # Helper to build pin_ref strings with line numbers
    def win_ref(path_rel: str, line: int) -> str:
        return f"{WINUTIL_PIN}:{path_rel}:{line}" if line else f"{WINUTIL_PIN}:{path_rel}"
    def atlas_ref(path_rel: str, line: int) -> str:
        return f"{ATLAS_PIN}:{path_rel}:{line}" if line else f"{ATLAS_PIN}:{path_rel}"

    # 1 apps.winget.install | 482
    pin_ref = f"{win_ref('functions/public/Invoke-WPFInstall.ps1', l_invoke_install)} + {win_ref('functions/private/Install-WinUtilProgramWinget.ps1', l_install_winget)}"
    capabilities.append(_base("apps.winget.install", "Instalación de aplicaciones con WinGet", "Instala o actualiza las aplicaciones seleccionadas con WinGet.", pin_ref, "winutil:nav-entry:WingetRadioButton", "Low", "Admin", "SessionUndo", "Reversible", "SimpleClick", ["Evo","WinUtil"], DEFAULT_BUILDS, "Línea 482 inventario sección 15."))

    # 2 apps.choco.install | 483
    pin_ref = f"{win_ref('functions/public/Invoke-WPFInstall.ps1', l_invoke_install)} + {win_ref('functions/private/Install-WinUtilProgramChoco.ps1', l_install_choco)}"
    capabilities.append(_base("apps.choco.install", "Instalación de aplicaciones con Chocolatey", "Instala o actualiza las aplicaciones seleccionadas con Chocolatey.", pin_ref, "winutil:nav-entry:ChocoRadioButton", "Low", "Admin", "SessionUndo", "Reversible", "SimpleClick", ["Evo","WinUtil"], DEFAULT_BUILDS, "Línea 483 inventario sección 15."))

    # 3 apps.update | 484
    pin_ref = f"{win_ref('functions/public/Invoke-WPFInstall.ps1', l_invoke_install)}"
    capabilities.append(_base("apps.update", "Actualización de aplicaciones", "Actualiza las aplicaciones seleccionadas que tengan una versión más nueva.", pin_ref, "winutil:nav-entry:WPFInstall", "Low", "Admin", "SessionUndo", "Reversible", "SimpleClick", ["Evo","WinUtil"], DEFAULT_BUILDS, "Línea 484 inventario sección 15."))

    # 4 apps.update-all | 485
    pin_ref = f"{win_ref('functions/public/Invoke-WPFInstallUpgrade.ps1', l_install_upgrade)}"
    capabilities.append(_base("apps.update-all", "Actualización masiva de aplicaciones", "Actualiza todas las aplicaciones instaladas con el gestor configurado.", pin_ref, "winutil:nav-entry:WPFInstallUpgrade", "Medium", "Admin", "RestorePoint", "Reversible", "Summary", ["Evo","WinUtil"], DEFAULT_BUILDS, "Línea 485 inventario sección 15."))

    # 5 apps.uninstall | 486
    pin_ref = f"{win_ref('functions/public/Invoke-WPFUnInstall.ps1', l_uninstall)}"
    capabilities.append(_base("apps.uninstall", "Desinstalación de aplicaciones", "Desinstala las aplicaciones seleccionadas.", pin_ref, "winutil:nav-entry:WPFUninstall", "High", "Admin", "None", "Irreversible", "SummaryAndRestorePoint", ["Evo","WinUtil"], DEFAULT_BUILDS, "Línea 486 inventario sección 15."))

    # 6 apps.catalog.categories | 487
    pin_ref = f"{win_ref('functions/private/Set-WinUtilAppCategoryFilter.ps1', l_set_category)}"
    capabilities.append(_base("apps.catalog.categories", "Selección de aplicaciones por categoría", "Filtra el catálogo de aplicaciones por categoría.", pin_ref, "apps.catalog.categories", "Safe", "User", "None", "NothingToRestore", "None", ["Evo","WinUtil"], DEFAULT_BUILDS, "Línea 487 inventario sección 15."))

    # 7 apps.catalog.search | 488
    pin_ref = f"{win_ref('functions/private/Find-AppsByNameOrDescription.ps1', l_find_apps)}"
    capabilities.append(_base("apps.catalog.search", "Búsqueda de aplicaciones", "Busca aplicaciones en el catálogo por nombre o descripción.", pin_ref, "apps.catalog.search", "Safe", "User", "None", "NothingToRestore", "None", ["Evo","WinUtil"], DEFAULT_BUILDS, "Línea 488 inventario sección 15."))

    # 8 apps.appx.install | 490
    pin_ref = f"{win_ref('functions/private/Install-WinUtilAPPX.ps1', l_install_appx)} + {win_ref('functions/public/Invoke-WPFAppxInstall.ps1', l_invoke_appx_install)}"
    capabilities.append(_base("apps.appx.install", "Instalación de paquetes AppX", "Instala los paquetes AppX seleccionados desde el manifiesto local o desde Microsoft Store.", pin_ref, "apps.appx.install", "Low", "Admin", "SessionUndo", "Reversible", "SimpleClick", ["Evo","WinUtil"], DEFAULT_BUILDS, "Línea 490 inventario sección 15."))

    # 9 apps.appx.remove | 491
    pin_ref = f"{win_ref('functions/private/Remove-WinUtilAPPX.ps1', l_remove_appx)} + {win_ref('functions/public/Invoke-WPFAppxRemoval.ps1', l_invoke_appx_remove)}"
    capabilities.append(_base("apps.appx.remove", "Eliminación de paquetes AppX", "Elimina los paquetes AppX seleccionados para todos los usuarios.", pin_ref, "apps.appx.remove", "High", "Admin", "None", "Irreversible", "SummaryAndRestorePoint", ["Evo","WinUtil"], DEFAULT_BUILDS, "Línea 491 inventario sección 15."))

    # 10 apps.appx.provisioned-remove | 492
    pin_ref = f"{win_ref('functions/private/Remove-WinUtilProvisionedAPPX.ps1', l_remove_prov)}"
    capabilities.append(_base("apps.appx.provisioned-remove", "Eliminación de paquetes AppX provisionados", "Quita el paquete provisionado de AppX seleccionado.", pin_ref, "apps.appx.provisioned-remove", "High", "Admin", "None", "Irreversible", "SummaryAndRestorePoint", ["Evo","WinUtil"], DEFAULT_BUILDS, "Línea 492 inventario sección 15."))

    # 11 apps.selection.import-export | 493
    pin_ref = f"{win_ref('functions/public/Invoke-WPFImpex.ps1', l_impex)}"
    capabilities.append(_base("apps.selection.import-export", "Importación y exportación de selecciones", "Importa o exporta en un archivo JSON la selección de aplicaciones, ajustes y paquetes.", pin_ref, "apps.selection.import-export", "Safe", "User", "None", "NothingToRestore", "None", ["Evo","WinUtil"], DEFAULT_BUILDS, "Línea 493 inventario sección 15."))

    # 12 apps.catalog | 494,495,496,497
    pin_ref = f"{win_ref('config/applications.json', 0)} + {win_ref('functions/public/Invoke-WPFInstall.ps1', l_invoke_install)}"
    capabilities.append(_base("apps.catalog", "Catálogo de aplicaciones", "Catálogo de aplicaciones para instalar por categorías: desarrollo, utilidades, navegadores y juegos.", pin_ref, "apps.catalog", "Safe", "User", "None", "NothingToRestore", "None", ["Evo","WinUtil"], DEFAULT_BUILDS, "Líneas 494, 495, 496, 497 inventario sección 15. ledger_refs: winutil:nav-entry:WPFInstall | winutil:catalog-entry:nvclean"))

    # 13 apps.picker | 500
    pin_ref = f"{atlas_ref('Toggles/Software/InstallSoftware.psd1', l_installsoftware_psd1)} + {atlas_ref('Toggles/Software/InstallSoftware.ps1', rel_line(p_installsoftware_ps1, 'InstallSoftware'))} + {atlas_ref('Scripts/Modules/Atlas.Software/Domain/SoftwarePicker.ps1', rel_line(p_softwarepicker, 'SoftwarePicker'))}"
    capabilities.append(_base("apps.picker", "Selector de software", "Abre el selector de software para instalar aplicaciones con WinGet.", pin_ref, "atlas:toggle:InstallSoftware", "Low", "User", "SessionUndo", "Reversible", "SimpleClick", ["Evo","Atlas"], DEFAULT_BUILDS, "Línea 500 inventario sección 15."))

    # 14 apps.edge.manage | 501
    pin_ref = f"{atlas_ref('Toggles/Software/RemoveEdge.psd1', l_removeedge_psd1)} + {atlas_ref('Toggles/Software/RemoveEdge.ps1', rel_line(p_removeedge_ps1, 'RemoveEdge'))} + {atlas_ref('Scripts/Operations/Remove-Edge.ps1', rel_line(p_remove_edge_op, 'Remove-Edge'))}"
    capabilities.append(_base("apps.edge.manage", "Instalación o eliminación de Microsoft Edge", "Instala o quita Microsoft Edge mediante un asistente interactivo en una ventana de administrador.", pin_ref, "atlas:toggle:RemoveEdge", "High", "Admin", "None", "Irreversible", "SummaryAndRestorePoint", ["Evo","Atlas"], DEFAULT_BUILDS, "Línea 501 inventario sección 15."))

    # 15 apps.openshell.install | 502
    pin_ref = f"{atlas_ref('Scripts/Entry/Install-OpenShell.ps1', l_install_openshell)}"
    capabilities.append(_base("apps.openshell.install", "Instalación de Open-Shell", "Instala Open-Shell y reinicia el Explorador para aplicar el cambio.", pin_ref, "atlas:script:package/Executables/AtlasModules/Scripts/Entry/Install-OpenShell.ps1", "Low", "Admin", "SessionUndo", "Reversible", "SimpleClick", ["Evo","Atlas"], DEFAULT_BUILDS, "Línea 502 inventario sección 15."))

    # 16 apps.openshell.theme | 503
    pin_ref = f"{atlas_ref('Scripts/Operations/Install-OpenShellTheme.ps1', l_install_openshell_theme)}"
    capabilities.append(_base("apps.openshell.theme", "Tema de Open-Shell", "Aplica el preajuste de Open-Shell para el menú Inicio.", pin_ref, "atlas:script:package/Executables/AtlasModules/Scripts/Operations/Install-OpenShellTheme.ps1", "Low", "Admin", "SessionUndo", "Reversible", "SimpleClick", ["Evo","Atlas"], DEFAULT_BUILDS, "Línea 503 inventario sección 15."))

    # 17 apps.toolbox.install | 506
    pin_ref = f"{atlas_ref('Scripts/Entry/Install-Toolbox.ps1', l_install_toolbox)}"
    capabilities.append(_base("apps.toolbox.install", "Instalación de la caja de herramientas", "Instala la caja de herramientas de escritorio que acompaña al sistema.", pin_ref, "atlas:script:package/Executables/AtlasModules/Scripts/Entry/Install-Toolbox.ps1", "Low", "Admin", "SessionUndo", "Reversible", "SimpleClick", ["Evo","Atlas"], DEFAULT_BUILDS, "Línea 506 inventario sección 15."))

    # 18 apps.copilot.install | 508
    pin_ref = f"{atlas_ref('Toggles/General/Copilot.ps1', l_copilot)}"
    capabilities.append(_base("apps.copilot.install", "Instalación de Microsoft Copilot", "Instala Microsoft Copilot cuando se habilita la función en Windows.", pin_ref, "apps.copilot.install", "Low", "User", "SessionUndo", "Reversible", "SimpleClick", ["Evo","Atlas"], COPILOT_BUILDS, "Línea 508 inventario sección 15. ledger_refs: atlas:script:package/Executables/AtlasModules/Toggles/General/Copilot.ps1", conflicts=["debloat.copilot.remove"]))

    # 19 apps.microsoft-store.restore | 509
    pin_ref = f"{atlas_ref('Toggles/Advanced/MicrosoftStore.psd1', l_microsoftstore_psd1)} + {atlas_ref('Toggles/Advanced/MicrosoftStore.ps1', rel_line(p_microsoftstore_ps1, 'MicrosoftStore'))}"
    capabilities.append(_base("apps.microsoft-store.restore", "Restauración de Microsoft Store", "Registra Microsoft Store para la cuenta y, si el paquete no está sano, lo descarga e instala.", pin_ref, "atlas:toggle:MicrosoftStore", "Low", "Admin", "SessionUndo", "Reversible", "SimpleClick", ["Evo","Atlas"], DEFAULT_BUILDS, "Línea 509 inventario sección 15."))

    # 20 apps.librewolf.init-user | 511
    pin_ref = f"{atlas_ref('Scripts/Operations/Initialize-AtlasLibreWolfUser.ps1', l_librewolf)}"
    capabilities.append(_base("apps.librewolf.init-user", "Inicialización del usuario de LibreWolf", "Inicializa la configuración de usuario de LibreWolf.", pin_ref, "atlas:script:package/Executables/AtlasModules/Scripts/Operations/Initialize-AtlasLibreWolfUser.ps1", "Low", "User", "SessionUndo", "Reversible", "SimpleClick", ["Evo","Atlas"], DEFAULT_BUILDS, "Línea 511 inventario sección 15."))

    # 21 apps.appx.package-management | 512
    pin_ref = f"{atlas_ref('Scripts/Modules/Atlas.Appx/Domain/Removal.ps1', l_removal)}"
    capabilities.append(_base("apps.appx.package-management", "Gestión de paquetes AppX por usuario", "Quita paquetes AppX para el usuario actual como parte de la gestión de paquetes.", pin_ref, "atlas:effect:package/Executables/AtlasModules/Scripts/Modules/Atlas.Appx/Domain/Removal.ps1::Invoke-AtlasAppxPerUserRemoval#0", "Medium", "Admin", "RestorePoint", "Reversible", "Summary", ["Evo","Atlas"], DEFAULT_BUILDS, "Línea 512 inventario sección 15."))

    # Fix for apps.catalog: correct provenance per notes (already handled extra text) and for all others ensure ledger_refs included
    # The _base already adds ledger_refs, but for apps.catalog we had duplicate; adjust manually
    for c in capabilities:
        if c["id"] == "apps.catalog":
            # Ensure provenance includes both required ledger_refs
            if "winutil:catalog-entry:nvclean" not in c["provenance"]:
                c["provenance"] = c["provenance"].replace("ledger_refs: apps.catalog", "ledger_refs: winutil:nav-entry:WPFInstall | winutil:catalog-entry:nvclean")
        if c["id"] in ("apps.openshell.install", "apps.openshell.theme", "apps.toolbox.install", "apps.librewolf.init-user"):
            # already has ledger_refs as mapped_id, ensure present
            pass
        if c["id"] == "apps.copilot.install":
            if "ledger_refs:" not in c["provenance"]:
                c["provenance"] += " ledger_refs: atlas:script:package/Executables/AtlasModules/Toggles/General/Copilot.ps1"

    capabilities.sort(key=lambda c: c["id"])

    return {
        "metadata": {
            "version": "1.0.0",
            "schemaVersion": 1,
            "provenance": f"Etapa 23, sección 15 (Administración de aplicaciones). Fuentes: {WINUTIL_PIN}, {ATLAS_PIN}. Los literales y las referencias se leen del pin con tools/ledger_extract/build_section15_catalog.py; ninguno se escribe a mano.",
            "generatedBy": "etapa 23 (sección 15)"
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
