# ADR-0016 — Sección 17: capacidades adicionales que no debemos perder

- **Estado**: Aceptado
- **Decide**: incorporar 15 capacidades con sectionId 17 (Specified, sin acciones) para las 15 líneas EVO-Exclusive de la sección 17 (líneas 565,566,569,572,575,578,581,584,587,590,593,596,599,602,605), trazables a ledger y sin pin
- **Contexto de código**: `catalog/capabilities/section17_additional.json` (15 caps evo.* Specified 0 acciones, DEFAULT_BUILDS 19045 22631 26100 26200, LF UTF-8 sin BOM 3 espacios orden por id), `tools/ledger_extract/build_section17_catalog.py` (generador determinista etapa 25, evo:exclusive ledger_refs), `tools/ledger_extract/verify_catalog_coverage.py` (COMPLETED_SECTIONS incluye 17, 334 caps 322 cubiertas 0 huecos), `inventory/ledger/inventory-reconciliation.tsv` (sec17 49 filas: 15 EVO-Exclusive +2 Absent +32 Informative)
- **Relacionado**: ADR-0015 (sección 16), ADR-0003/0005 (reversibilidad/expresividad). No toca `src/`.

## Contexto

La sección 17 (líneas 559–607, 49 filas) es el cajón final del inventario: funcionalidades EVO propias que no existen en WinUtil ni AtlasOS pero el responsable pide no perder. 15 filas EVO-Exclusive describen: opciones de instalación, restauración de ajustes, registro de estados, detección de drift, informes de entorno, ISO, USB, reparación, control de privilegios, operaciones TrustedInstaller, controles individuales, actualización del programa, diagnóstico de instalación, compatibilidad por versiones y automatización. Dos filas Absent-At-Pin (563 Perfiles y presets, 591 No como motor propio) quedan registradas pero sin capacidad aún — son deuda explícita.

## Decisión

### 1) 15 capacidades sección 17 quedan Specified sin acciones

| id | línea | riesgo | privilegio | restauración |
|---|---|---|---|---|
| evo.install.options | 565 | Low | Admin | None |
| evo.settings.restore | 566 | Low | Admin | SessionUndo |
| evo.state.registry | 569 | Safe | User | None |
| evo.changes.detect | 572 | Safe | User | None |
| evo.environment.report | 575 | Safe | User | None |
| evo.iso.install | 578 | Low | Admin | None |
| evo.usb.create | 581 | Low | Admin | None |
| evo.repair.windows | 584 | Medium | Admin | SessionUndo |
| evo.privilege.control | 587 | Medium | Admin | None |
| evo.trustedinstaller.operations | 590 | High | TrustedInstaller | RestorePoint |
| evo.controls.individual | 593 | Safe | User | None |
| evo.program.update | 596 | Low | User | None |
| evo.diagnostics.install | 599 | Low | Admin | SessionUndo |
| evo.compatibility.versions | 602 | Safe | User | None |
| evo.automation | 605 | Medium | Admin | SessionUndo |

Todas variants Evo, supportedBuilds DEFAULT_BUILDS, provenance `evo:exclusive:17/<línea>` con ledger_refs EVO-Exclusive. Estado Specified porque no hay acción del motor que exprese directamente estas orquestaciones (requieren módulos futuros).

### 2) Dos Absent sin capacidad

563 Perfiles y presets y 591 Operaciones TrustedInstaller (No como motor propio) quedan Absent-At-Pin en ledger, sin capacidad. Se documentan como pendientes de diseño (no se inventa implementación).

## Consecuencias y Reservas

- Todo Specified sin ejecutar; sin acciones hasta que exista módulo dedicado (gestor de perfiles, broker TI, instalador ISO/USB, etc.).
- Validación Windows real pendiente igual que sección 16 (ver etapa25 Reservas).
- Cifras: 334 capacidades 146 Implemented 188 Specified 447 acciones secciones 1-17 ledger 588 filas 321 Mapped 144 Absent 71 Informative 51 EVO 1 Mapped-To-App. Cobertura 322/322 verificada.

Los cambios de motor quedan para una etapa posterior (referencia: commit 0b739105).
