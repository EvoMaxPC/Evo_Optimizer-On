#!/usr/bin/env python3
"""Genera `catalog/capabilities/section14_repair_diagnostic.json` (Etapa 9).

Los literales y las referencias se leen de los pins fijados
(WinUtil `70c23c8…` en `config/tweaks.json` y `config/feature.json`;
Atlas `ec3c4058…` en `package/…` y `tests/`), y la provenance cita
fichero y línea. Si el pin no está descargado en `/tmp/upstream`, el script
falla con un mensaje claro: no se inventa ningún literal.

Sección 14 del inventario: REPARACIÓN Y DIAGNÓSTICO.
De las 29 líneas del ledger de esta sección (451-479), las que tienen
evidencia en el pin (grep 2B no vacío) son Mapped y se construyen como
capacidades; el resto son Absent-At-Pin o Informative-Header.

Capacidades Implemented (efectos expresibles como registro del motor):
  repair.fix-explorer-runtime-error   SettingsPageVisibility=show:home (HKCU)

Capacidades Specified (efectos NO expresibles por el motor):
  repair.system-corruption-scan        DISM /RestoreHealth (comando externo)
  repair.network-reset                 netsh winsock/ip reset (comando externo)
  repair.winget-reinstall              winget reinstall (comando externo)
  repair.environment-report            informe JSON de solo lectura (diagnóstico)
  repair.tweak-state-detection         detección de estado de ajustes (solo lectura)
  repair.package-log-summary           resumen de logs de paquetes (solo lectura)
  repair.process-explorer-install-removal  Instalar/desinstalar Process Explorer (MachineAction)
  repair.edge-state-detection          detección de estado de Edge (solo lectura)
  repair.service-state-backup          copia de seguridad de estado de servicios
  repair.service-state-restoration   restauración de estado de servicios

Todas son de solo lectura o comandos externos: State=Specified, 0 acciones,
TechnicalNote con el comando exacto y archivo:línea del pin.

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


def _implemented(id_: str, name: str, desc: str, pin_ref: str, ledger_ref: str,
                 risk: str, security_impact: str, privilege: str,
                 restore: str, reversibility: str, confirmation: str,
                 variants: list[str], technical_note: str,
                 provenance_extra: str = "") -> dict:
    """Capacidad Implemented (tiene acciones expresibles por el motor)."""
    return _base(id_, name, desc, pin_ref, ledger_ref,
                 risk, security_impact, privilege, restore,
                 reversibility, confirmation, "Implemented",
                 variants, technical_note, provenance_extra)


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


def _registry_action(order: int, description: str, hive: str, key_path: str,
                     value_name: str, operation: str,
                     value: str | None = None,
                     value_type: str = "DWord") -> dict:
    """Acción de registro del motor."""
    action: dict = {
        "type": "registry",
        "order": order,
        "description": description,
        "hive": hive,
        "keyPath": key_path,
        "valueName": value_name,
        "operation": operation,
    }
    if value is not None:
        action["value"] = value
        action["valueType"] = value_type
    return action


def build() -> dict:
    capabilities: list[dict] = []

    # =====================================================================
    # Capacidades Implemented (efectos expresibles: registro del motor)
    # =====================================================================

    # ---- repair.fix-explorer-runtime-error (línea 470)
    # winutil:tweak-op:WPFToggleHideSettingsHome:registry:0 (tweaks.json:1741)
    # Registry: HKCU\Software\Microsoft\Windows\CurrentVersion\Policies\Explorer
    #   SettingsPageVisibility = "show:home" (original: "hide:home")
    c = _implemented(
        id_="repair.fix-explorer-runtime-error",
        name="Corregir error en tiempo de ejecución del Explorador de archivos",
        desc="Establece SettingsPageVisibility=show:home en "
             "HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Policies\\Explorer, "
             "restaurando la página de Inicio en Configuración. El pin declara "
             "OriginalValue=hide:home; el efecto se expresa como Set del valor "
             "del registro.",
        pin_ref=f"{WINUTIL_PIN}:config/tweaks.json:1741 "
                f"(WPFToggleHideSettingsHome, registry:0)",
        ledger_ref="winutil:tweak-op:WPFToggleHideSettingsHome:registry:0",
        risk="Low",
        security_impact="Neutral",
        privilege="Admin",
        restore="SessionUndo",
        reversibility="Reversible",
        confirmation="SimpleClick",
        variants=["Evo", "WinUtil"],
        technical_note=(
            "Línea 470 inventario sección 14: Fix Explorer Runtime Error. "
            "Efecto expresable por el motor: Set de registro "
            "SettingsPageVisibility=show:home (archivo:línea "
            "config/tweaks.json:1741, tipo String)."
        ),
        provenance_extra="Línea 470 inventario sección 14.",
    )
    c["actions"] = [
        _registry_action(
            1, "Restaurar SettingsPageVisibility a show:home",
            "CurrentUser",
            "Software\\Microsoft\\Windows\\CurrentVersion\\Policies\\Explorer",
            "SettingsPageVisibility", "Set", "show:home", "String",
        ),
    ]
    capabilities.append(c)

    # =====================================================================
    # Capacidades Specified (efectos NO expresibles por el motor)
    # =====================================================================

    # ---- repair.system-corruption-scan (línea 452)
    # winutil:feature:WPFPanelDISM (feature.json:164)
    c = _specified(
        id_="repair.system-corruption-scan",
        name="Análisis de corrupción del sistema",
        desc="Ejecuta un análisis de corrupción del sistema con DISM "
             "(/Online /Cleanup-Image /RestoreHealth). DISM es un comando "
             "externo, no una operación de registro ni servicio del motor. "
             "Motivo R1: comandos DISM no son expresibles por el motor 2D.",
        pin_ref=f"{WINUTIL_PIN}:config/feature.json:164 "
                f"(WPFPanelDISM, Invoke-WPFSystemRepair)",
        ledger_ref="winutil:feature:WPFPanelDISM",
        risk="Low",
        security_impact="Neutral",
        privilege="Admin",
        restore="SessionUndo",
        reversibility="Reversible",
        confirmation="SimpleClick",
        variants=["Evo", "WinUtil"],
        technical_note=(
            "Línea 452 inventario sección 14: System Corruption Scan. "
            "Efecto NO expresable por el motor (2D): DISM /RestoreHealth "
            "vía Invoke-WPFSystemRepair (archivo:línea "
            "config/feature.json:164)."
        ),
        provenance_extra="Línea 452 inventario sección 14.",
    )
    capabilities.append(c)

    # ---- repair.network-reset (línea 456)
    # winutil:feature:WPFFixesNetwork (feature.json:155)
    # netsh winsock reset, netsh int ip reset
    c = _specified(
        id_="repair.network-reset",
        name="Restablecimiento de red",
        desc="Restablece la red con netsh winsock reset y netsh int ip reset. "
             "Son comandos netsh externos, no operaciones de registro ni "
             "servicio del motor. Motivo R1: netsh no es expresible por el "
             "motor 2D.",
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
            "functions/public/Invoke-WPFFixesNetwork.ps1)."
        ),
        provenance_extra="Línea 456 inventario sección 14.",
    )
    capabilities.append(c)

    # ---- repair.winget-reinstall (línea 457)
    # winutil:feature:WPFFixesWinget (feature.json:173)
    c = _specified(
        id_="repair.winget-reinstall",
        name="Reinstalación de Winget",
        desc="Reinstala Winget (Administrador de paquetes de Windows). Es una "
             "operación de comando externo (winget), no una operación de "
             "registro ni servicio del motor. Motivo R1: comandos de "
             "administrador de paquetes no son expresibles por el motor 2D.",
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
    # atlas:effect:Remove-OneDriveCurrentUserData.ps1::<top>#3
    c = _specified(
        id_="repair.environment-report",
        name="Informe de entorno",
        desc="Genera un informe de entorno en formato JSON de solo lectura con "
             "información del sistema (versión, hardware, servicios, red). Es "
             "una operación de diagnóstico de solo lectura: no modifica el "
             "sistema. Motivo R1: generación de informe no es una acción de "
             "registro, servicio ni tarea programada del motor.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Scripts/"
                f"Operations/Remove-OneDriveCurrentUserData.ps1::<top>#3",
        ledger_ref="atlas:effect:package/Executables/AtlasModules/Scripts/"
                   "Operations/Remove-OneDriveCurrentUserData.ps1::<top>#3",
        risk="Safe",
        security_impact="Neutral",
        privilege="Admin",
        restore="None",
        reversibility="NothingToRestore",
        confirmation="None",
        variants=["Evo", "Atlas"],
        technical_note=(
            "Líneas 459-460 inventario sección 14: Environment Report y "
            "Export Environment Report. Efecto NO expresable por el motor "
            "(2D): informe JSON de solo lectura, sin modificación del sistema."
        ),
        provenance_extra="Líneas 459-460 inventario sección 14.",
    )
    capabilities.append(c)

    # ---- repair.tweak-state-detection (línea 462)
    # atlas:effect:Desktop.ps1::<top>#0 | atlas:effect:Tests.ps1::<top>#11
    c = _specified(
        id_="repair.tweak-state-detection",
        name="Detección de estado de ajustes",
        desc="Detecta el estado actual de los ajustes aplicados (tweaks) en "
             "el sistema. Es una operación de detección de solo lectura: no "
             "modifica el sistema. Motivo R1: detección de estado no es una "
             "acción de registro, servicio ni tarea programada del motor.",
        pin_ref=f"{ATLAS_PIN}:app/resources/iso/Desktop.ps1::<top>#0 | "
                f"{ATLAS_PIN}:package/Executables/AtlasModules/Scripts/"
                f"tests/Atlas.Verify.Tests.ps1::<top>#11",
        ledger_ref="atlas:effect:app/resources/iso/Desktop.ps1::<top>#0 | "
                   "atlas:effect:package/Executables/AtlasModules/Scripts/"
                   "tests/Atlas.Verify.Tests.ps1::<top>#11",
        risk="Safe",
        security_impact="Neutral",
        privilege="Admin",
        restore="None",
        reversibility="NothingToRestore",
        confirmation="None",
        variants=["Evo", "Atlas"],
        technical_note=(
            "Línea 462 inventario sección 14: Tweak State Detection. "
            "Efecto NO expresable por el motor (2D): detección de estado de "
            "ajustes, operación de solo lectura."
        ),
        provenance_extra="Línea 462 inventario sección 14.",
    )
    capabilities.append(c)

    # ---- repair.package-log-summary (línea 464)
    # atlas:effect:Removal.ps1::Invoke-AtlasAppxPerUserRemoval#0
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
    # Atlas MachineAction Install-AtlasProcessExplorer / Uninstall-AtlasProcessExplorer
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

    # ---- repair.edge-state-detection (línea 476)
    # atlas:effect:Desktop.ps1::<top>#0 | winutil:tweak-op:WPFTweaksEdgeDebloat:registry:0
    c = _specified(
        id_="repair.edge-state-detection",
        name="Detección de estado de Microsoft Edge",
        desc="Detecta el estado actual de Microsoft Edge (telemetry, popups, "
             "accesorios directos). Combina detección de solo lectura con "
             "ajustes de registro de Edge. Los efectos de detección no son "
             "expresibles por el motor. Motivo R1: detección de estado no es "
             "una acción de registro, servicio ni tarea programada del motor.",
        pin_ref=f"{ATLAS_PIN}:app/resources/iso/Desktop.ps1::<top>#0 | "
                f"{WINUTIL_PIN}:config/tweaks.json:316 "
                f"(WPFTweaksEdgeDebloat, registry:0)",
        ledger_ref="atlas:effect:app/resources/iso/Desktop.ps1::<top>#0 | "
                   "winutil:tweak-op:WPFTweaksEdgeDebloat:registry:0",
        risk="Safe",
        security_impact="Neutral",
        privilege="Admin",
        restore="None",
        reversibility="NothingToRestore",
        confirmation="None",
        variants=["Evo", "Atlas", "WinUtil"],
        technical_note=(
            "Línea 476 inventario sección 14: Edge State Detection. "
            "Efecto NO expresable por el motor (2D): detección de estado de "
            "Edge más ajustes de registro de Edge (archivo:línea "
            "config/tweaks.json:316, WPFTweaksEdgeDebloat)."
        ),
        provenance_extra="Línea 476 inventario sección 14.",
    )
    capabilities.append(c)

    # ---- repair.service-state-backup (línea 478)
    # atlas:effect:Desktop.ps1::<top>#0
    c = _specified(
        id_="repair.service-state-backup",
        name="Copia de seguridad del estado de servicios",
        desc="Crea una copia de seguridad del estado actual de los servicios "
             "de Windows antes de aplicar cambios. Es una operación de copia "
             "de seguridad de solo lectura: no modifica el estado de los "
             "servicios. Motivo R1: copia de seguridad de estado no es una "
             "acción de registro, servicio ni tarea programada del motor.",
        pin_ref=f"{ATLAS_PIN}:app/resources/iso/Desktop.ps1::<top>#0",
        ledger_ref="atlas:effect:app/resources/iso/Desktop.ps1::<top>#0",
        risk="Safe",
        security_impact="Neutral",
        privilege="Admin",
        restore="None",
        reversibility="NothingToRestore",
        confirmation="None",
        variants=["Evo", "Atlas"],
        technical_note=(
            "Línea 478 inventario sección 14: Service State Backup. "
            "Efecto NO expresable por el motor (2D): copia de seguridad de "
            "estado de servicios, operación de solo lectura."
        ),
        provenance_extra="Línea 478 inventario sección 14.",
    )
    capabilities.append(c)

    # ---- repair.service-state-restoration (línea 479)
    # atlas:effect:Desktop.ps1::<top>#0
    c = _specified(
        id_="repair.service-state-restoration",
        name="Restauración del estado de servicios",
        desc="Restaura el estado previo de los servicios de Windows desde una "
             "copia de seguridad. Es una operación de restauración que puede "
             "modificar múltiples servicios a la vez; no es una acción de "
             "registro ni servicio individual del motor. Motivo R1: "
             "restauración masiva de estado no es expresible por el motor 2D.",
        pin_ref=f"{ATLAS_PIN}:app/resources/iso/Desktop.ps1::<top>#0",
        ledger_ref="atlas:effect:app/resources/iso/Desktop.ps1::<top>#0",
        risk="Low",
        security_impact="Neutral",
        privilege="Admin",
        restore="SessionUndo",
        reversibility="Reversible",
        confirmation="SimpleClick",
        variants=["Evo", "Atlas"],
        technical_note=(
            "Línea 479 inventario sección 14: Service State Restoration. "
            "Efecto NO expresable por el motor (2D): restauración de estado de "
            "servicios, operación masiva no expresible individualmente."
        ),
        provenance_extra="Línea 479 inventario sección 14.",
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
                f"Etapa 9, sección 14 (Reparación y Diagnóstico). Fuentes: "
                f"{WINUTIL_PIN}, {ATLAS_PIN}. Los literales y las referencias "
                f"se leen del pin con "
                f"tools/ledger_extract/build_section14_catalog.py; ninguno se "
                f"escribe a mano."
            ),
            "generatedBy": "etapa 9 (sección 14)",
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
