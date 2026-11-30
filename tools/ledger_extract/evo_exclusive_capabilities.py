#!/usr/bin/env python3
"""IDs de capacidades EVO-exclusive que no tienen equivalente en los ledgers de origen (WinUtil/Atlas).

Se trata de capacidades creadas específicamente para EVO (seccion 14 Reparacion y Diagnostico,
y la linea 136 de seccion 4) que se mapean a acciones del ledger pero no existen como item_id
en winutil-items.tsv, winutil-apps.tsv, atlas-toggles.tsv, etc.

Estos IDs son validos para el validador de conciliacion y la matriz de cobertura aunque no
aparezcan en los TSVs de origen, porque son capacidades atomicas del catalogo EVO.
"""

EVO_EXCLUSIVE_CAPABILITY_IDS = frozenset({
    # Seccion 4 - Windows Update (linea 136)
    "updates.windows-update.mode",
    # Seccion 14 - Reparacion y Diagnostico (capacidades nuevas, sin equivalente en ledgers fuente)
    "repair.dism-restore-health",
    "repair.sfc-scan",
    "repair.system-corruption-scan",
    "repair.windows-components",
    "repair.atlas-network-defaults",
    "privacy.telemetry.no-telemetry-package",
    "repair.environment-report",
    "repair.tweak-state-detection",
    "repair.package-log-summary",
    "repair.windows-installer-errors",
    "repair.explorer-restart",
    "repair.microsoft-store-reset",
    "repair.safe-mode",
    "privacy.telemetry.diagtrack",
    "repair.service-state-backup",
    "repair.service-state-restoration",
    # Nuevas capacidades de la Etapa 9C (lineas 455, 456, 457, 458, 461, 463, 465, 467, 476, 477)
    "repair.network-configuration-reset",
    "repair.ntp-fix",
    "repair.winget-reinstall",
    "repair.installed-appx-detection",
    "repair.dns-benchmark",
    "repair.recent-logs",
    "repair.system-health-check",
    "repair.edge-state-detection",
    "repair.winget-trust-verification",
})
