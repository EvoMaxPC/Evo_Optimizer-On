# Matriz de cobertura maestra — paso 5

Generado por `tools/ledger_extract/generate_coverage_matrix.py`. No editar a mano.

- Filas de la conciliacion: **588**
- `inventory/ledger/inventory-reconciliation.tsv` sha256 `446ba7b8d4b024f06f85c71e29e92b4632f2d47bfefed09500e0cbd47b7981e0`
- Pins: Atlas `ec3c4058`, WinUtil `70c23c80`

## 1. Totales por estado

| Estado | Filas | % |
|---|---:|---:|
| `Mapped` | 208 | 35.4 % |
| `Mapped-To-App` | 5 | 0.9 % |
| `EVO-Exclusive` | 37 | 6.3 % |
| `Absent-At-Pin` | 267 | 45.4 % |
| `Informative-Header` | 71 | 12.1 % |
| **Total** | **588** | 100.0 % |

## 2. Tabla cruzada seccion x estado

| Sec | Mapped | M-App | EVO | Ausente | Info | Total |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 3 | 0 | 1 | 23 | 2 | 29 |
| 2 | 17 | 0 | 0 | 23 | 2 | 42 |
| 3 | 6 | 0 | 0 | 34 | 2 | 42 |
| 4 | 14 | 0 | 0 | 9 | 3 | 26 |
| 5 | 7 | 0 | 0 | 18 | 3 | 28 |
| 6 | 6 | 0 | 11 | 12 | 3 | 32 |
| 7 | 7 | 0 | 10 | 10 | 2 | 29 |
| 8 | 18 | 0 | 0 | 1 | 2 | 21 |
| 9 | 31 | 0 | 0 | 25 | 2 | 58 |
| 10 | 29 | 0 | 0 | 17 | 2 | 48 |
| 11 | 4 | 0 | 0 | 20 | 2 | 26 |
| 12 | 24 | 0 | 0 | 2 | 2 | 28 |
| 13 | 9 | 0 | 0 | 13 | 3 | 25 |
| 14 | 27 | 0 | 0 | 0 | 2 | 29 |
| 15 | 1 | 5 | 0 | 23 | 3 | 32 |
| 16 | 5 | 0 | 0 | 35 | 4 | 44 |
| 17 | 0 | 0 | 15 | 2 | 32 | 49 |
| **Total** | **208** | **5** | **37** | **267** | **71** | **588** |

## 3. Cobertura WinUtil

| Conjunto | Total | Mapeados | Cobertura |
|---|---:|---:|---:|
| Items de WinUtil | 162 | 56 | 34.6 % |
| Operaciones de tweak de WinUtil | 179 | 15 | 8.4 % |
| Apps de WinUtil | 239 | 5 | 2.1 % |

Las apps se referencian con `winutil:catalog-entry:<id>` desde la seccion 15; los items con `winutil:item:*` / `winutil:tweak-op:*` / `winutil:feature:*`.

## 4. Cobertura Atlas

| Conjunto | Total | Mapeados | Cobertura |
|---|---:|---:|---:|
| Toggles | 91 | 30 | 33.0 % |
| Entradas de manifiesto | 182 (177 habilitadas) | 10 | 5.5 % |
| Valores `.reg` (`atlas-reg-entries.tsv`) | 327 | 0 | 0.0 % |
| Ficheros `.reg` | 11 | — | n/d |
| Efectos de script (`atlas-effects.tsv`) | 986 | 12 | 1.2 % |
| Ficheros inventariados (`atlas-files.tsv`) | 1082 | — | n/d |

## 5. Capacidades atomicas para el catalogo EVO

| Concepto | Valor |
|---|---:|
| `mapped_ids` distintos en toda la conciliacion | 155 |
| De ellos, apps de WinUtil | 5 |
| De ellos, items de WinUtil | 56 |
| De ellos, toggles Atlas | 30 |
| De ellos, entradas de manifiesto Atlas | 10 |
| De ellos, operaciones de tweak de WinUtil | 15 |
| De ellos, efectos de script de Atlas | 12 |
| De ellos, valores `.reg` de Atlas | 0 |
| De ellos, sin ledger de origen reconocido | 0 |

Ademas, las filas `EVO-Exclusive` (37) son capacidades que el catalogo EVO debe aportar por si mismo, sin contraparte en los pins.

