#!/usr/bin/env python3
"""Genera catalog/capabilities/section17_additional.json (Etapa 25).

Sección 17 del inventario: CAPACIDADES ADICIONALES QUE NO DEBEMOS PERDER.
49 filas en ledger (32 Informative-Header, 15 EVO-Exclusive, 2 Absent-At-Pin).
Las 15 EVO-Exclusive son requisitos EVO puros sin equivalente en WinUtil/AtlasOS;
se modelan como 15 capacidades Specified sin acciones (sin pin, sin acción motora
aún, pero trazables a línea de inventario).

Salida determinista: orden por id, LF, UTF-8 sin BOM, 3 espacios.
"""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "catalog" / "capabilities" / "section17_additional.json"
DEFAULT_BUILDS = [19045, 22631, 26100, 26200]

def _base(id_, name, desc, line, risk, privilege, restore, reversibility, confirmation, extra=""):
    return {
        "id": id_,
        "name": name,
        "description": desc,
        "sectionId": 17,
        "risk": risk,
        "securityImpact": "Neutral",
        "privilege": privilege,
        "restore": restore,
        "reversibility": reversibility,
        "confirmation": confirmation,
        "state": "Specified",
        "variants": ["Evo"],
        "conflictsWith": [],
        "dependsOn": [],
        "supportedBuilds": list(DEFAULT_BUILDS),
        "provenance": f"evo:exclusive:17/{line}. ledger_refs: EVO-Exclusive. Línea {line} inventario sección 17. EVO CLEAN — capacidad propia sin equivalente en WinUtil/AtlasOS; sin pin, sin acción motora aún (Specified).",
        "technicalNote": f"Origen: EVO exclusivo, línea {line} sec17 — pendiente de implementación; ver inventory-reconciliation.tsv:17/{line}.{extra}",
        "actions": [],
    }

def build() -> dict:
    caps = [
        _base("evo.install.options", "Opciones de instalación", "Permite elegir qué componentes y ajustes se aplican durante la instalación.", "565", "Low","Admin","None","NothingToRestore","SimpleClick"),
        _base("evo.settings.restore", "Restauración de ajustes", "Restaura una configuración guardada previamente con sus valores.", "566", "Low","Admin","SessionUndo","Reversible","SimpleClick"),
        _base("evo.state.registry", "Registro de estados", "Guarda el estado aplicado de cada capacidad para auditoría y deshacer.", "569", "Safe","User","None","NothingToRestore","None"),
        _base("evo.changes.detect", "Detección de cambios externos", "Detecta cambios hechos fuera de este programa y los marca como drift.", "572", "Safe","User","None","NothingToRestore","None"),
        _base("evo.environment.report", "Informes de entorno", "Genera un informe del entorno actual de Windows para diagnóstico.", "575", "Safe","User","None","NothingToRestore","None"),
        _base("evo.iso.install", "Instalación desde ISO", "Prepara o valida una ISO de Windows para instalación.", "578", "Low","Admin","None","NothingToRestore","SimpleClick"),
        _base("evo.usb.create", "Creación de USB booteable", "Crea un USB booteable a partir de una ISO.", "581", "Low","Admin","None","NothingToRestore","SimpleClick"),
        _base("evo.repair.windows", "Reparación de Windows", "Ejecuta rutinas de reparación del sistema Windows.", "584", "Medium","Admin","RestorePoint","Reversible","Summary"),
        _base("evo.privilege.control", "Control de privilegios", "Valida y solicita elevación o TrustedInstaller cuando corresponde.", "587", "Medium","Admin","None","NothingToRestore","Summary"),
        _base("evo.trustedinstaller.operations", "Operaciones TrustedInstaller", "Envuelve operaciones que requieren TrustedInstaller vía broker.", "590", "High","TrustedInstaller","RestorePoint","Reversible","SummaryAndRestorePoint"),
        _base("evo.controls.individual", "Controles individuales", "Ofrece controles por capacidad individual con confirmación y rollback.", "593", "Safe","User","None","NothingToRestore","None"),
        _base("evo.program.update", "Actualización del programa", "Comprueba y aplica actualizaciones de este programa.", "596", "Low","User","None","NothingToRestore","SimpleClick", extra=" Programa: EVO Optimizer-On."),
        _base("evo.diagnostics.install", "Diagnóstico de instalación", "Valida la instalación y repara inconsistencias detectadas.", "599", "Low","Admin","SessionUndo","Reversible","SimpleClick"),
        _base("evo.compatibility.versions", "Compatibilidad por versiones", "Filtra capacidades según build y versión de Windows.", "602", "Safe","User","None","NothingToRestore","None"),
        _base("evo.automation", "Automatización", "Automatiza secuencias de optimización con confirmación única.", "605", "Medium","Admin","RestorePoint","Reversible","Summary"),
    ]
    caps.sort(key=lambda c: c["id"])
    return {
        "metadata": {
            "version": "1.0.0",
            "schemaVersion": 1,
            "provenance": "Sección 17 (capacidades adicionales) — 15 EVO-Exclusive del inventario líneas 565,566,569,572,575,578,581,584,587,590,593,596,599,602,605. Generado por tools/ledger_extract/build_section17_catalog.py determinista; Specified sin acciones.",
            "generatedBy": "etapa 25 (sección 17)"
        },
        "capabilities": caps,
    }

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    doc = build()
    text = json.dumps(doc, indent=3, ensure_ascii=False) + "\n"
    if args.check:
        current = OUT.read_text(encoding="utf-8") if OUT.is_file() else ""
        if current != text:
            print(f"{OUT} NO coincide", file=sys.stderr)
            import difflib
            for l in difflib.unified_diff(current.splitlines(), text.splitlines(), fromfile="disco", tofile="generado", lineterm=""):
                print(l)
            return 1
        print(f"{OUT.name} reproducible: OK ({len(doc['capabilities'])} caps)")
        return 0
    OUT.write_text(text, encoding="utf-8", newline="\n")
    print(f"escrito {OUT} ({len(doc['capabilities'])} caps)")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
