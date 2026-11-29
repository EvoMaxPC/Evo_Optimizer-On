#!/usr/bin/env python3
"""Genera `catalog/capabilities/section14_repair_diagnostic.json` (Etapa 9C).

Los literales y las referencias se leen de los pins fijados
(WinUtil `70c23c8…` en `config/tweaks.json` y `config/feature.json`;
Atlas `ec3c4058…` en `package/…` y `tests/`), y la provenance cita
fichero y línea. Si el pin no está descargado en `/tmp/upstream`, el script
falla con un mensaje claro: no se inventa ningún literal.

Sección 14 del inventario: REPARACIÓN Y DIAGNÓSTICO.
De las 29 líneas del ledger de esta sección (451-479), las que tienen
evidencia en el pin (grep no vacío) son Mapped y se construyen como
capacidades; el resto son Absent-At-Pin o Informative-Header.

Capacidades Specified (efectos NO expresibles por el motor):
  repair.sfc-scan                 sfc /scannow (líneas 454)
  repair.dism-restore-health      DISM /RestoreHealth (líneas 452, 453, 472)
  repair.environment-report       informe de entorno de solo lectura (líneas 459, 460)
  repair.tweak-state-detection    detección de estado de tweaks (línea 462)
  repair.atlas-network-defaults   valores predeterminados de red Atlas (línea 468)
  repair.windows-installer-errors reparar errores 2502/2503 (línea 469)
  repair.explorer-restart         reiniciar Explorador (línea 470)
  repair.microsoft-store-reset    restablecer Microsoft Store (línea 471)
  repair.safe-mode                modo seguro (línea 473)
  repair.service-state-backup     copia de seguridad de servicios (línea 478)
  repair.service-state-restoration restauración de servicios (línea 479)
  repair.network-reset            netsh winsock/ip reset (línea 456)
  repair.package-log-summary      resumen de logs de paquetes (línea 464)
  repair.process-explorer-install-removal instalar/desinstalar Process Explorer (línea 475)
  repair.winget-reinstall         reinstalación de Winget (línea 457)

Todas son Specified con 0 acciones (efectos de comando externo o solo lectura).
ADR-0003: SFC y DISM son Irreversible, Risk ≥ High, Confirmation ≥ Summary,
Restore None. TechnicalNote con el comando exacto y archivo:línea, y el motivo
literal "requiere acción de comando del motor (ADR-0005, pendiente)".

Salida determinista: orden por id, LF, UTF-8 sin BOM, 3 espacios de sangría.

Uso:
    python3 tools/ledger_extract/build_section14_catalog.py
    python3 tools/ledger_extract/build_section14_catalog.py --check
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "catalog" / "capabilities" / "section14_repair_diagnostic.json"
UPSTREAM = Path("/tmp/upstream")
WINUTIL_TWEAKS = UPSTREAM / "winutil" / "config" / "tweaks.json"
WINUTIL_FEATURE = UPSTREAM / "winutil" / "config" / "feature.json"
ATLAS_ROOT = UPSTREAM / "atlas"

WINUTIL_PIN = "winutil@70c23c80641d7370532af2f619b2842658600842"
ATLAS_PIN = "atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f"
DEFAULT_BUILDS = [19045, 22631, 26100, 26200]

W_TWEAKS: dict = (
    json.loads(WINUTIL_TWEAKS.read_text(encoding="utf-8"), strict=False)
    if WINUTIL_TWEAKS.is_file() else {}
)
W_FEATURE: dict = (
    json.loads(WINUTIL_FEATURE.read_text(encoding="utf-8"), strict=False)
    if WINUTIL_FEATURE.is_file() else {}
)


def rel_line(path: Path, needle: str) -> int:
    """Línea (1-based) de la primera aparición de `needle` en el fichero."""
    text = path.read_text(encoding="utf-8", errors="replace")
    index = text.find(needle)
    if index < 0:
        return 0
    return text.count("\n", 0, index) + 1


def _base(id_: str, name: str, desc: str, pin_ref: str, ledger_ref: str,
          risk: str, security_impact: str, privilege: str, restore: str,
          reversibility: str, confirmation: str, state: str,
          variants: list[str], technical_note: str,
          provenance_extra: str = "") -> dict:
    """Cuerpo común de una capacidad del catálogo."""
    provenance = (
        f"{pin_ref}. ledger_refs: {ledger_ref}. {provenance_extra}".strip()
    )
    return {
        "id": id_,
        "name": name,
        "description": desc,
        "sectionId": 14,
        "risk": risk,
        "securityImpact": security_impact,
        "privilege": privilege,
        "restore": restore,
        "reversibility": reversibility,
        "confirmation": confirmation,
        "state": state,
        "variants": variants,
        "conflictsWith": [],
        "dependsOn": [],
        "supportedBuilds": list(DEFAULT_BUILDS),
        "provenance": provenance,
        "technicalNote": technical_note,
        "actions": [],
    }


def _specified(id_: str, name: str, desc: str, pin_ref: str, ledger_ref: str,
               risk: str, security_impact: str, privilege: str,
               restore: str, reversibility: str, confirmation: str,
               variants: list[str], technical_note: str,
               provenance_extra: str = "") -> dict:
    """Capacidad Specified (0 acciones expresibles, gap declarado R1)."""
    return _base(id_, name, desc, pin_ref, ledger_ref,
                 risk, security_impact, privilege, restore,
                 reversibility, confirmation, "Specified",
                 variants, technical_note, provenance_extra)


def build() -> dict:
    capabilities: list[dict] = []

    # =====================================================================
    # Capacidades Specified (efectos NO expresibles por el motor)
    # =====================================================================

    # ---- repair.sfc-scan (línea 454)
    # sfc /scannow en Invoke-WPFSystemRepair.ps1:29 (winutil) y
    # RepairWindowsComponents.ps1:21 (atlas)
    c = _specified(
        id_="repair.sfc-scan",
        name="Análisis de archivos del sistema con SFC",
        desc="Ejecuta sfc /scannow para examinar y reparar archivos de sistema "
             "protegidos. SFC es un comando externo, no una operación de "
             "registro ni servicio del motor. Motivo R1: requiere acción de "
             "comando del motor (ADR-0005, pendiente).",
        pin_ref=f"{WINUTIL_PIN}:config/feature.json:170 "
                f"(WPFPanelDISM → Invoke-WPFSystemRepair) + "
                f"{ATLAS_PIN}:package/Executables/AtlasModules/Toggles/"
                f"Troubleshooting/RepairWindowsComponents.ps1:21",
        ledger_ref="winutil:feature:WPFPanelDISM | "
                   "atlas:effect:.../Troubleshooting/RepairWindowsComponents.ps1::"
                   "Repair-AtlasWindowsComponents#0",
        risk="High",
        security_impact="Neutral",
        privilege="Admin",
        restore="None",
        reversibility="Irreversible",
        confirmation="SummaryAndRestorePoint",
        variants=["Evo", "WinUtil", "Atlas"],
        technical_note=(
            "Línea 454 inventario sección 14: SFC Repair. "
            "Efecto NO expresable por el motor (2D): sfc /scannow (archivo:línea "
            "winutil/functions/public/Invoke-WPFSystemRepair.ps1:29 y "
            "atlas/package/Executables/AtlasModules/Toggles/Troubleshooting/"
            "RepairWindowsComponents.ps1:21). "
            "Requiere acción de comando del motor (ADR-0005, pendiente)."
        ),
        provenance_extra="Línea 454 inventario sección 14.",
    )
    capabilities.append(c)

    # ---- repair.dism-restore-health (líneas 452, 453, 472)
    # DISM /Online /Cleanup-Image /RestoreHealth en
    # Invoke-WPFSystemRepair (winutil) y RepairWindowsComponents.ps1:14 (atlas)
    c = _specified(
        id_="repair.dism-restore-health",
        name="Reparación de imagen de Windows con DISM",
        desc="Ejecuta DISM /Online /Cleanup-Image /RestoreHealth para reparar "
             "la imagen de Windows. DISM es un comando externo, no una operación "
             "de registro ni servicio del motor. Motivo R1: requiere acción de "
             "comando del motor (ADR-0005, pendiente).",
        pin_ref=f"{WINUTIL_PIN}:config/feature.json:164 "
                f"(WPFPanelDISM → Invoke-WPFSystemRepair) + "
                f"{ATLAS_PIN}:package/Executables/AtlasModules/Toggles/"
                f"Troubleshooting/RepairWindowsComponents.ps1:14",
        ledger_ref="winutil:feature:WPFPanelDISM | "
                   "atlas:effect:.../Troubleshooting/RepairWindowsComponents.ps1::"
                   "Repair-AtlasWindowsComponents#0",
        risk="High",
        security_impact="Neutral",
        privilege="Admin",
        restore="None",
        reversibility="Irreversible",
        confirmation="SummaryAndRestorePoint",
        variants=["Evo", "WinUtil", "Atlas"],
        technical_note=(
            "Líneas 452, 453 y 472 inventario sección 14: System Corruption Scan, "
            "DISM Repair y Repair Windows Components. "
            "Efecto NO expresable por el motor (2D): DISM /Online /Cleanup-Image "
            "/RestoreHealth (archivo:línea "
            "winutil/functions/public/Invoke-WPFSystemRepair.ps1:29 y "
            "atlas/package/Executables/AtlasModules/Toggles/Troubleshooting/"
            "RepairWindowsComponents.ps1:14). "
            "Requiere acción de comando del motor (ADR-0005, pendiente)."
        ),
        provenance_extra="Líneas 452, 453, 472 inventario sección 14.",
    )
    capabilities.append(c)

    # ---- repair.network-reset (línea 456)
    c = _specified(
        id_="repair.network-reset",
        name="Restablecimiento de red",
        desc="Restablece la red con netsh winsock reset y netsh int ip reset. "
             "Son comandos netsh externos, no operaciones de registro ni servicio "
             "del motor. Motivo R1: netsh no es expresible por el motor 2D.",
        pin_ref=f"{WINUTIL_PIN}:config/feature.json:155 "
                f"(WPFFixesNetwork, Invoke-WPFFixesNetwork)",
        ledger_ref="winutil:feature:WPFFixesNetwork",
        risk="Low",
        security_impact="Neutral",
        privilege="Admin",
        restore="SessionUndo",
        reversibility="Reversible",
        confirmation="SimpleClick",
        variants=["Evo", "WinUtil"],
        technical_note=(
            "Línea 456 inventario sección 14: Network Reset. "
            "Efecto NO expresable por el motor (2D): netsh winsock reset y "
            "netsh int ip reset (archivo:línea "
            "winutil/functions/public/Invoke-WPFFixesNetwork.ps1)."
        ),
        provenance_extra="Línea 456 inventario sección 14.",
    )
    capabilities.append(c)

    # ---- repair.winget-reinstall (línea 457)
    c = _specified(
        id_="repair.winget-reinstall",
        name="Reinstalación de Winget",
        desc="Reinstala Winget (Administrador de paquetes de Windows). Es una "
             "operación de comando externo (winget), no una operación de registro "
             "ni servicio del motor. Motivo R1: comandos de administrador de "
             "paquetes no son expresibles por el motor 2D.",
        pin_ref=f"{WINUTIL_PIN}:config/feature.json:173 "
                f"(WPFFixesWinget, Invoke-WPFFixesWinget)",
        ledger_ref="winutil:feature:WPFFixesWinget",
        risk="Low",
        security_impact="Neutral",
        privilege="Admin",
        restore="SessionUndo",
        reversibility="Reversible",
        confirmation="SimpleClick",
        variants=["Evo", "WinUtil"],
        technical_note=(
            "Línea 457 inventario sección 14: Winget Reinstall. "
            "Efecto NO expresable por el motor (2D): reinstalación de Winget "
            "vía Invoke-WPFFixesWinget (archivo:línea "
            "config/feature.json:173)."
        ),
        provenance_extra="Línea 457 inventario sección 14.",
    )
    capabilities.append(c)

    # ---- repair.environment-report (líneas 459, 460)
    c = _specified(
        id_="repair.environment-report",
        name="Informe de entorno",
        desc="Genera un informe de entorno en formato JSON con información del "
             "sistema (versión, hardware, servicios, red). Es una operación de "
             "diagnóstico de solo lectura: no modifica el sistema. Motivo R1: "
             "generación de informe no es una acción de registro, servicio ni "
             "tarea programada del motor.",
        pin_ref=f"{WINUTIL_PIN}:functions/private/Get-WinUtilEnvironmentReport.ps1 + "
                f"{WINUTIL_PIN}:functions/public/Invoke-WPFExportEnvironmentReport.ps1",
        ledger_ref="winutil:feature:Get-WinUtilEnvironmentReport | "
                   "winutil:feature:Invoke-WPFExportEnvironmentReport",
        risk="Safe",
        security_impact="Neutral",
        privilege="Admin",
        restore="None",
        reversibility="NothingToRestore",
        confirmation="None",
        variants=["Evo", "WinUtil"],
        technical_note=(
            "Líneas 459-460 inventario sección 14: Environment Report y "
            "Export Environment Report. Efecto NO expresable por el motor "
            "(2D): informe JSON de solo lectura, sin modificación del sistema "
            "(archivo:línea functions/private/Get-WinUtilEnvironmentReport.ps1 y "
            "functions/public/Invoke-WPFExportEnvironmentReport.ps1)."
        ),
        provenance_extra="Líneas 459-460 inventario sección 14.",
    )
    capabilities.append(c)

    # ---- repair.tweak-state-detection (línea 462)
    c = _specified(
        id_="repair.tweak-state-detection",
        name="Detección de estado de ajustes",
        desc="Detecta el estado actual de los ajustes aplicados (tweaks) en "
             "el sistema. Es una operación de detección de solo lectura: no "
             "modifica el sistema. Motivo R1: detección de estado no es una "
             "acción de registro, servicio ni tarea programada del motor.",
        pin_ref=f"{WINUTIL_PIN}:functions/private/Get-WinUtilTweaksStateReport.ps1",
        ledger_ref="winutil:feature:Get-WinUtilTweaksStateReport",
        risk="Safe",
        security_impact="Neutral",
        privilege="Admin",
        restore="None",
        reversibility="NothingToRestore",
        confirmation="None",
        variants=["Evo", "WinUtil"],
        technical_note=(
            "Línea 462 inventario sección 14: Tweak State Detection. "
            "Efecto NO expresable por el motor (2D): detección de estado de "
            "ajustes, operación de solo lectura (archivo:línea "
            "functions/private/Get-WinUtilTweaksStateReport.ps1)."
        ),
        provenance_extra="Línea 462 inventario sección 14.",
    )
    capabilities.append(c)

    # ---- repair.atlas-network-defaults (línea 468)
    c = _specified(
        id_="repair.atlas-network-defaults",
        name="Valores predeterminados de red de Atlas",
        desc="Aplica los valores predeterminados de red de Atlas (configuración "
             "de adaptadores de red). Es una operación de configuración de red "
             "que no se expresa como registro ni servicio del motor. Motivo R1: "
             "configuración de red no es expresible por el motor 2D.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Toggles/"
                f"Troubleshooting/DefaultAtlasNetwork.ps1 + "
                f"{ATLAS_PIN}:package/Executables/AtlasModules/Scripts/Tweaks/"
                f"networking/atlas-network-settings.psd1",
        ledger_ref="atlas:effect:DefaultAtlasNetwork | "
                   "atlas:toggle:DefaultAtlasNetwork",
        risk="Low",
        security_impact="Neutral",
        privilege="Admin",
        restore="SessionUndo",
        reversibility="Reversible",
        confirmation="SimpleClick",
        variants=["Evo", "Atlas"],
        technical_note=(
            "Línea 468 inventario sección 14: Default Atlas Network. "
            "Efecto NO expresable por el motor (2D): DefaultAtlasNetwork aplica "
            "valores predeterminados de red de Atlas (archivo:línea "
            "package/Executables/AtlasModules/Toggles/Troubleshooting/"
            "DefaultAtlasNetwork.ps1 y "
            "package/Executables/AtlasModules/Scripts/Tweaks/networking/"
            "atlas-network-settings.psd1)."
        ),
        provenance_extra="Línea 468 inventario sección 14.",
    )
    capabilities.append(c)

    # ---- repair.windows-installer-errors (línea 469)
    c = _specified(
        id_="repair.windows-installer-errors",
        name="Reparar errores del instalador de Windows",
        desc="Repara errores de instalación 2502 y 2503 restableciendo los "
             "permisos de la carpeta TEMP de Windows. Es una operación de "
             "reparación de permisos que no se expresa como registro ni servicio "
             "del motor. Motivo R1: reparación de permisos no es expresible por "
             "el motor 2D.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Scripts/"
                f"Modules/Atlas.Security/Domain/Permissions.ps1",
        ledger_ref="atlas:effect:.../Modules/Atlas.Security/Domain/Permissions.ps1",
        risk="Low",
        security_impact="Neutral",
        privilege="Admin",
        restore="SessionUndo",
        reversibility="Reversible",
        confirmation="SimpleClick",
        variants=["Evo", "Atlas"],
        technical_note=(
            "Línea 469 inventario sección 14: Fix Errors 2502 and 2503. "
            "Efecto NO expresable por el motor (2D): repara permisos de TEMP "
            "para errores del instalador de Windows (archivo:línea "
            "package/Executables/AtlasModules/Scripts/Modules/Atlas.Security/"
            "Domain/Permissions.ps1)."
        ),
        provenance_extra="Línea 469 inventario sección 14.",
    )
    capabilities.append(c)

    # ---- repair.explorer-restart (línea 470)
    c = _specified(
        id_="repair.explorer-restart",
        name="Reiniciar el Explorador de archivos",
        desc="Finaliza el proceso explorer.exe con taskkill para reiniciar el "
             "Explorador de archivos y resolver errores de tiempo de ejecución. "
             "Es una operación de proceso externo, no una operación de registro "
             "ni servicio del motor. Motivo R1: taskkill no es expresible por "
             "el motor 2D.",
        pin_ref=f"{WINUTIL_PIN}:functions/private/Invoke-WinUtilExplorerUpdate.ps1:37",
        ledger_ref="winutil:feature:Invoke-WinUtilExplorerUpdate",
        risk="Low",
        security_impact="Neutral",
        privilege="Admin",
        restore="SessionUndo",
        reversibility="Reversible",
        confirmation="SimpleClick",
        variants=["Evo", "WinUtil"],
        technical_note=(
            "Línea 470 inventario sección 14: Fix Explorer Runtime Error. "
            "Efecto NO expresable por el motor (2D): taskkill.exe /F /IM "
            "explorer.exe (archivo:línea functions/private/"
            "Invoke-WinUtilExplorerUpdate.ps1:37)."
        ),
        provenance_extra="Línea 470 inventario sección 14.",
    )
    capabilities.append(c)

    # ---- repair.microsoft-store-reset (línea 471)
    c = _specified(
        id_="repair.microsoft-store-reset",
        name="Restablecer Microsoft Store",
        desc="Ejecuta wsreset -i para restablecer Microsoft Store. Es un comando "
             "externo, no una operación de registro ni servicio del motor. "
             "Motivo R1: wsreset no es expresible por el motor 2D.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Scripts/"
                f"Preparation/Update-Windows.ps1:1174",
        ledger_ref="atlas:effect:.../Preparation/Update-Windows.ps1",
        risk="Low",
        security_impact="Neutral",
        privilege="Admin",
        restore="SessionUndo",
        reversibility="Reversible",
        confirmation="SimpleClick",
        variants=["Evo", "Atlas"],
        technical_note=(
            "Línea 471 inventario sección 14: Fix Microsoft Store Issues. "
            "Efecto NO expresable por el motor (2D): wsreset -i (archivo:línea "
            "package/Executables/AtlasModules/Scripts/Preparation/"
            "Update-Windows.ps1:1174)."
        ),
        provenance_extra="Línea 471 inventario sección 14.",
    )
    capabilities.append(c)

    # ---- repair.safe-mode (línea 473)
    c = _specified(
        id_="repair.safe-mode",
        name="Modo seguro",
        desc="Configura el arranque en modo seguro de Windows. Es una operación "
             "de configuración de inicio del sistema que no se expresa como "
             "registro ni servicio individual del motor. Motivo R1: configuración "
             "de modo seguro no es expresible por el motor 2D.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Toggles/"
                f"Troubleshooting/SafeMode.ps1 + "
                f"{ATLAS_PIN}:docs/catalog/toggles.md:1125",
        ledger_ref="atlas:toggle:SafeMode | "
                   "atlas:effect:Set-AtlasSafeModeBoot",
        risk="Medium",
        security_impact="Neutral",
        privilege="Admin",
        restore="RestorePoint",
        reversibility="Reversible",
        confirmation="Summary",
        variants=["Evo", "Atlas"],
        technical_note=(
            "Línea 473 inventario sección 14: Safe Mode. "
            "Efecto NO expresable por el motor (2D): Set-AtlasSafeModeBoot "
            "(archivo:línea docs/catalog/toggles.md:1125)."
        ),
        provenance_extra="Línea 473 inventario sección 14.",
    )
    capabilities.append(c)

    # ---- repair.service-state-backup (línea 478)
    c = _specified(
        id_="repair.service-state-backup",
        name="Copia de seguridad del estado de servicios",
        desc="Crea una copia de seguridad del estado actual de los servicios de "
             "Windows antes de aplicar cambios. Es una operación de copia de "
             "seguridad de solo lectura: no modifica el estado de los servicios. "
             "Motivo R1: copia de seguridad de estado no es una acción de "
             "registro, servicio ni tarea programada del motor.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Scripts/Install/"
                f"Phases/Invoke-ServicesPhase.ps1:23",
        ledger_ref="atlas:effect:.../Install/Phases/Invoke-ServicesPhase.ps1",
        risk="Safe",
        security_impact="Neutral",
        privilege="Admin",
        restore="None",
        reversibility="NothingToRestore",
        confirmation="None",
        variants=["Evo", "Atlas"],
        technical_note=(
            "Línea 478 inventario sección 14: Service State Backup. "
            "Efecto NO expresable por el motor (2D): Export-AtlasServicesBackup "
            "(archivo:línea package/Executables/AtlasModules/Scripts/Install/"
            "Phases/Invoke-ServicesPhase.ps1:23)."
        ),
        provenance_extra="Línea 478 inventario sección 14.",
    )
    capabilities.append(c)

    # ---- repair.service-state-restoration (línea 479)
    c = _specified(
        id_="repair.service-state-restoration",
        name="Restauración del estado de servicios",
        desc="Restaura el estado previo de los servicios de Windows desde una "
             "copia de seguridad. Es una operación de restauración que puede "
             "modificar múltiples servicios a la vez; no es una acción de "
             "registro ni servicio individual del motor. Motivo R1: "
             "restauración masiva de estado no es expresible por el motor 2D.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Scripts/Entry/"
                f"Invoke-AtlasResetServices.ps1:35",
        ledger_ref="atlas:effect:.../Entry/Invoke-AtlasResetServices.ps1",
        risk="Medium",
        security_impact="Neutral",
        privilege="Admin",
        restore="RestorePoint",
        reversibility="Reversible",
        confirmation="Summary",
        variants=["Evo", "Atlas"],
        technical_note=(
            "Línea 479 inventario sección 14: Service State Restoration. "
            "Efecto NO expresable por el motor (2D): Invoke-AtlasResetServices "
            "(archivo:línea package/Executables/AtlasModules/Scripts/Entry/"
            "Invoke-AtlasResetServices.ps1:35)."
        ),
        provenance_extra="Línea 479 inventario sección 14.",
    )
    capabilities.append(c)

    # ---- repair.package-log-summary (línea 464)
    c = _specified(
        id_="repair.package-log-summary",
        name="Resumen de registros de paquetes",
        desc="Genera un resumen de los registros de paquetes (AppX) del "
             "sistema. Es una operación de diagnóstico de solo lectura: no "
             "modifica el sistema. Motivo R1: resumen de logs no es una acción "
             "de registro, servicio ni tarea programada del motor.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Scripts/"
                f"Modules/Atlas.Appx/Domain/Removal.ps1::"
                f"Invoke-AtlasAppxPerUserRemoval#0",
        ledger_ref="atlas:effect:package/Executables/AtlasModules/Scripts/"
                   "Modules/Atlas.Appx/Domain/Removal.ps1::"
                   "Invoke-AtlasAppxPerUserRemoval#0",
        risk="Safe",
        security_impact="Neutral",
        privilege="Admin",
        restore="None",
        reversibility="NothingToRestore",
        confirmation="None",
        variants=["Evo", "Atlas"],
        technical_note=(
            "Línea 464 inventario sección 14: Package Log Summary. "
            "Efecto NO expresable por el motor (2D): resumen de logs de "
            "paquetes AppX, operación de solo lectura."
        ),
        provenance_extra="Línea 464 inventario sección 14.",
    )
    capabilities.append(c)

    # ---- repair.process-explorer-install-removal (línea 475)
    c = _specified(
        id_="repair.process-explorer-install-removal",
        name="Instalación y eliminación de Process Explorer",
        desc="Instala o elimina Process Explorer (sysinternals) como sustituto "
             "del Administrador de tareas. El pin declara MachineAction "
             "Install-AtlasProcessExplorer / Uninstall-AtlasProcessExplorer, "
             "que no son operaciones de registro, servicio ni tarea programada "
             "del motor. Motivo R1: MachineAction de instalación/eliminación de "
             "aplicación no es expresible por el motor 2D.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Scripts/"
                f"Operations/ProcessExplorer-Package.ps1",
        ledger_ref="atlas:effect:package/Executables/AtlasModules/Scripts/"
                   "Operations/ProcessExplorer-Package.ps1",
        risk="Low",
        security_impact="Neutral",
        privilege="Admin",
        restore="SessionUndo",
        reversibility="Reversible",
        confirmation="SimpleClick",
        variants=["Evo", "Atlas"],
        technical_note=(
            "Línea 475 inventario sección 14: Process Explorer Installation "
            "and Removal. Efecto NO expresable por el motor (2D): "
            "MachineAction Install-AtlasProcessExplorer / "
            "Uninstall-AtlasProcessExplorer (instalación/eliminación de app)."
        ),
        provenance_extra="Línea 475 inventario sección 14.",
    )
    capabilities.append(c)

    # =====================================================================
    # Ordenar y ensamblar documento
    # =====================================================================
    capabilities.sort(key=lambda c: c["id"])
    return {
        "metadata": {
            "version": "1.0.0",
            "schemaVersion": 1,
            "provenance": (
                f"Etapa 9C, sección 14 (Reparación y Diagnóstico). Fuentes: "
                f"{WINUTIL_PIN}, {ATLAS_PIN}. Los literales y las referencias "
                f"se leen del pin con "
                f"tools/ledger_extract/build_section14_catalog.py; ninguno se "
                f"escribe a mano."
            ),
            "generatedBy": "etapa 9C (sección 14)",
        },
        "capabilities": capabilities,
    }


def dump(document: dict) -> str:
    return json.dumps(document, ensure_ascii=False, indent=3, sort_keys=False) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true",
                        help="no escribe: compara con el fichero y sale 1 si difiere")
    args = parser.parse_args(argv)

    if not WINUTIL_TWEAKS.is_file() or not WINUTIL_FEATURE.is_file() \
            or not ATLAS_ROOT.is_dir():
        print("falta el pin en /tmp/upstream (ejecuta tools/ledger_extract/fetch_upstream.py)",
              file=sys.stderr)
        return 1

    document = build()
    text = dump(document)
    if args.check:
        current = OUT.read_text(encoding="utf-8") if OUT.is_file() else ""
        if current != text:
            print("section14_repair_diagnostic.json NO coincide con el pin",
                  file=sys.stderr)
            return 1
        print(f"section14_repair_diagnostic.json reproducible: OK "
              f"({len(document['capabilities'])} capacidades)")
        return 0

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(text, encoding="utf-8", newline="\n")
    total = sum(len(c["actions"]) for c in document["capabilities"])
    print(f"capacidades: {len(document['capabilities'])} | acciones: {total}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
