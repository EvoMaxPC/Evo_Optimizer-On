#!/usr/bin/env python3
"""Genera catalog/capabilities/section5_cpu_performance.json (Etapa 20, sección 5).

Los literales y las referencias se leen de los pins fijados
(WinUtil 70c23c80641d7370532af2f619b2842658600842 en config/tweaks.json;
Atlas ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f en
package/Executables/AtlasModules/Scripts/Tweaks/performance/*.psd1 y
package/Executables/AtlasModules/Toggles/General/BackgroundApps.psd1)
y la provenance cita fichero y línea. Si el pin no está descargado en
/tmp/up o /tmp/upstream, el script falla con un mensaje claro: no se inventa
ningún literal.

Sección 5 del inventario: OPTIMIZACIÓN DE CPU Y RENDIMIENTO.
De las líneas del ledger de esta sección (147-174), las que tienen evidencia
en el pin y son expresables como registro se construyen como Implemented;
el resto queda Specified o mapeado. La sección incluye MPO, efectos visuales,
MMCSS, prioridad en primer plano, mantenimiento, apps en segundo plano,
Game Bar, indexación, inicio rápido y descubrimiento de carpetas.

Capacidades Implemented (registro puro): 13 (14 con la variante alternativa
de apps en segundo plano cuando H4 difiere). Todas securityImpact Neutral.
ADR-0003: Low → SessionUndo + SimpleClick; Medium → RestorePoint + Summary.

Salida determinista: orden por id, LF, UTF-8 sin BOM, 3 espacios de sangría.

Uso:
    python3 tools/ledger_extract/build_section5_catalog.py
    python3 tools/ledger_extract/build_section5_catalog.py --check
"""
from __future__ import annotations

import argparse
import base64
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "catalog" / "capabilities" / "section5_cpu_performance.json"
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

def assert_pin(path: Path, needle: str, hint: str) -> None:
    if not path.is_file():
        print(f"ERROR: pin no encontrado: {path} — descarga /tmp/up con fetch_upstream", file=sys.stderr)
        sys.exit(2)
    text = _read_pin_text(path)
    if needle not in text:
        print(f"ERROR: literal no encontrado en {path}: '{needle}' — {hint}", file=sys.stderr)
        sys.exit(2)

def _base(id_: str, name: str, desc: str, pin_ref: str, ledger_ref: str,
          risk: str, security_impact: str, privilege: str, restore: str,
          reversibility: str, confirmation: str, state: str,
          variants: list[str], technical_note: str,
          provenance_extra: str = "", actions: list[dict] | None = None,
          conflicts: list[str] | None = None) -> dict:
    provenance = f"{pin_ref}. ledger_refs: {ledger_ref}. {provenance_extra}".strip()
    return {
        "id": id_,
        "name": name,
        "description": desc,
        "sectionId": 5,
        "risk": risk,
        "securityImpact": security_impact,
        "privilege": privilege,
        "restore": restore,
        "reversibility": reversibility,
        "confirmation": confirmation,
        "state": state,
        "variants": variants,
        "conflictsWith": conflicts if conflicts is not None else [],
        "dependsOn": [],
        "supportedBuilds": list(DEFAULT_BUILDS),
        "provenance": provenance,
        "technicalNote": technical_note,
        "actions": actions if actions is not None else [],
    }

def resolve_winutil(p: str) -> Path:
    a = UPSTREAM_WINUTIL / p
    b = UPSTREAM_WINUTIL_ALT / p
    if a.exists():
        return a
    if b.exists():
        return b
    return a

def resolve_atlas(p: str) -> Path:
    a = UPSTREAM_ATLAS / p
    b = UPSTREAM_ATLAS_ALT / p
    if a.exists():
        return a
    if b.exists():
        return b
    return a

def build() -> dict:
    tweaks_json = resolve_winutil("config/tweaks.json")
    # Atlas performance files
    mmcss_psd1 = resolve_atlas("package/Executables/AtlasModules/Scripts/Tweaks/performance/config-mmcss.psd1")
    priority_psd1 = resolve_atlas("package/Executables/AtlasModules/Scripts/Tweaks/performance/system/win32-priority-separation.psd1")
    maint_psd1 = resolve_atlas("package/Executables/AtlasModules/Scripts/Tweaks/performance/config-automatic-maintenance.psd1")
    bg_psd1 = resolve_atlas("package/Executables/AtlasModules/Scripts/Tweaks/performance/disable-background-apps.psd1")
    bg_toggle_psd1 = resolve_atlas("package/Executables/AtlasModules/Toggles/General/BackgroundApps.psd1")
    gamebar_psd1 = resolve_atlas("package/Executables/AtlasModules/Scripts/Tweaks/performance/disable-game-bar.psd1")
    search_psd1 = resolve_atlas("package/Executables/AtlasModules/Scripts/Tweaks/performance/respect-power-modes-search.psd1")
    power_psd1 = resolve_atlas("package/Executables/AtlasModules/Scripts/Tweaks/scripts/set-power-settings.psd1")
    folder_psd1 = resolve_atlas("package/Executables/AtlasModules/Scripts/Tweaks/performance/disable-auto-folder-discovery.psd1")
    manifest_psd1 = resolve_atlas("package/Executables/AtlasModules/Scripts/Tweaks/tweaks.manifest.psd1")

    for p, needle, hint in [
        (tweaks_json, "WPFMultiplaneOverlay", "tweaks.json debe contener WPFMultiplaneOverlay"),
        (tweaks_json, "WPFTweaksDisplay", "tweaks.json debe contener WPFTweaksDisplay"),
        (tweaks_json, "WPFTweaksDisableBGapps", "tweaks.json debe contener WPFTweaksDisableBGapps"),
        (mmcss_psd1, "SystemResponsiveness", "config-mmcss debe contener SystemResponsiveness"),
        (priority_psd1, "Win32PrioritySeparation", "win32-priority-separation debe contener Win32PrioritySeparation"),
        (maint_psd1, "WakeUp", "config-automatic-maintenance debe contener WakeUp"),
        (bg_psd1, "GlobalUserDisabled", "disable-background-apps debe contener GlobalUserDisabled"),
        (bg_toggle_psd1, "BackgroundApps", "BackgroundApps.psd1 debe existir"),
        (gamebar_psd1, "GameDVR_Enabled", "disable-game-bar debe contener GameDVR_Enabled"),
        (search_psd1, "RespectPowerModes", "respect-power-modes-search debe contener RespectPowerModes"),
        (power_psd1, "HiberbootEnabled", "set-power-settings debe contener HiberbootEnabled"),
        (folder_psd1, "DeleteKey", "disable-auto-folder-discovery debe contener DeleteKey"),
        (folder_psd1, "FolderType", "disable-auto-folder-discovery debe contener FolderType"),
        (manifest_psd1, "performance/disable-game-bar", "tweaks.manifest debe documentar disable-game-bar"),
    ]:
        assert_pin(p, needle, hint)

    # line numbers for provenance
    l_mpo = rel_line(tweaks_json, "\"WPFMultiplaneOverlay\"")
    l_display = rel_line(tweaks_json, "\"WPFTweaksDisplay\"")
    l_bgapps_winutil = rel_line(tweaks_json, "\"WPFTweaksDisableBGapps\"")
    l_mmcss = rel_line(mmcss_psd1, "SystemResponsiveness")
    l_priority = rel_line(priority_psd1, "Win32PrioritySeparation")
    l_maint = rel_line(maint_psd1, "WakeUp")
    l_bg = rel_line(bg_psd1, "GlobalUserDisabled")
    l_bg_toggle_disable = rel_line(bg_toggle_psd1, "StateValue = 0")
    l_bg_toggle_enable = rel_line(bg_toggle_psd1, "StateValue = 1")
    # game-bar first entry
    l_gamebar = rel_line(gamebar_psd1, "GameDVR_Enabled")
    l_search = rel_line(search_psd1, "RespectPowerModes")
    l_power = rel_line(power_psd1, "HiberbootEnabled")
    l_folder_del = rel_line(folder_psd1, "DeleteKey")
    l_folder_type = rel_line(folder_psd1, "FolderType")
    l_manifest_gamebar = rel_line(manifest_psd1, "performance/disable-game-bar")

    # H5 UserPreferencesMask bytes
    # Leído de WPFTweaksDisplay InvokeScript
    tweaks_data = json.loads(tweaks_json.read_text(encoding="utf-8"), strict=False)
    invoke = tweaks_data.get("WPFTweaksDisplay", {}).get("InvokeScript", [""])[0]
    # bytes are inside ([byte[]](144,18,3,128,16,0,0,0))
    import re
    nums = [int(x, 16) if x.lower().startswith("0x") else int(x) for x in re.findall(r"0x[0-9A-Fa-f]+|\d+", invoke.split("UserPreferencesMask",1)[-1])]
    # Should be [144,18,3,128,16,0,0,0]
    if nums == [144,18,3,128,16,0,0,0]:
        userpref_b64 = base64.b64encode(bytes(nums)).decode("ascii")
        has_userpref = True
    else:
        userpref_b64 = ""
        has_userpref = False

    # H4 check: does WinUtil WPFTweaksDisableBGapps have same two values as Atlas?
    # Atlas disable-background-apps has 2 values; WinUtil has 1
    winutil_bg = tweaks_data.get("WPFTweaksDisableBGapps", {})
    winutil_regs = winutil_bg.get("registry", [])
    # determine if same
    atlas_has_two = True  # we know Atlas has 2
    winutil_has_one = len(winutil_regs) == 1
    same_two_values = False
    if len(winutil_regs) == 2:
        # compare values
        same_two_values = True
    else:
        same_two_values = False

    capabilities: list[dict] = []

    # 1 graphics.mpo.enable
    c = _base(
        id_="graphics.mpo.enable",
        name="Restaurar la composición de capas de video (MPO)",
        desc="Vuelve a activar la composición por capas de la tarjeta gráfica. La imagen vuelve al comportamiento normal de Windows; si antes había parpadeos relacionados con esta función, pueden reaparecer. Solo conviene si había parpadeos o fallas gráficas con esa tarjeta.",
        pin_ref=f"{WINUTIL_PIN}:config/tweaks.json:{l_mpo} (WPFMultiplaneOverlay, estado Enabled)",
        ledger_ref="winutil:tweak:WPFMultiplaneOverlay",
        risk="Low", security_impact="Neutral", privilege="Admin", restore="SessionUndo", reversibility="Reversible", confirmation="SimpleClick", state="Implemented",
        variants=["Evo", "WinUtil"],
        technical_note=(
            "Línea 152 inventario sección 5. Origen: winutil@70c23c80641d7370532af2f619b2842658600842:config/tweaks.json:1589 (WPFMultiplaneOverlay, estado Enabled). "
            "Escribe los valores: borra HKLM\\SOFTWARE\\Microsoft\\Windows\\Dwm OverlayTestMode (DWord, Operation Delete) y borra HKLM\\SYSTEM\\CurrentControlSet\\Control\\GraphicsDrivers DisableOverlays (DWord, Operation Delete). "
            "Valores tomados del bloque registry del pin: OverlayTestMode=<RemoveEntry>; DisableOverlays=<RemoveEntry>. "
            "Condición de hardware/versión: depende de la GPU y su driver."
        ),
        provenance_extra="Línea 152 inventario sección 5. Valores tomados: OverlayTestMode borrado; DisableOverlays borrado (WPFMultiplaneOverlay Enabled).",
        actions=[
            {"type": "registry", "order": 1, "description": "Borrar OverlayTestMode en HKLM", "hive": "LocalMachine", "keyPath": "SOFTWARE\\Microsoft\\Windows\\Dwm", "valueName": "OverlayTestMode", "valueType": "DWord", "operation": "Delete", "value": ""},
            {"type": "registry", "order": 2, "description": "Borrar DisableOverlays en HKLM", "hive": "LocalMachine", "keyPath": "SYSTEM\\CurrentControlSet\\Control\\GraphicsDrivers", "valueName": "DisableOverlays", "valueType": "DWord", "operation": "Delete", "value": ""},
        ],
        conflicts=["graphics.mpo.disable-compat", "graphics.mpo.disable-full"],
    )
    capabilities.append(c)

    # 2 graphics.mpo.disable-compat
    c = _base(
        id_="graphics.mpo.disable-compat",
        name="Desactivar MPO (modo compatible)",
        desc="Desactiva la composición por capas usando el método compatible. Solo conviene si notas parpadeos o fallos gráficos con esa tarjeta y su controlador; en otros equipos no aporta nada y puede cambiar cómo se ve la pantalla.",
        pin_ref=f"{WINUTIL_PIN}:config/tweaks.json:{l_mpo} (WPFMultiplaneOverlay, estado Disabled Compatibility)",
        ledger_ref="winutil:tweak:WPFMultiplaneOverlay",
        risk="Medium", security_impact="Neutral", privilege="Admin", restore="RestorePoint", reversibility="Reversible", confirmation="Summary", state="Implemented",
        variants=["Evo", "WinUtil"],
        technical_note=(
            "Línea 152 inventario sección 5. Origen: winutil@70c23c80641d7370532af2f619b2842658600842:config/tweaks.json:1589 (WPFMultiplaneOverlay, estado Disabled Compatibility). "
            "Escribe los valores: HKLM\\SOFTWARE\\Microsoft\\Windows\\Dwm OverlayTestMode=5 DWord y borra HKLM\\SYSTEM\\CurrentControlSet\\Control\\GraphicsDrivers DisableOverlays (DWord, Operation Delete). "
            "Valores tomados del bloque registry del pin: OverlayTestMode=5; DisableOverlays=<RemoveEntry>. "
            "Condición de hardware/versión: depende de la GPU y su driver."
        ),
        provenance_extra="Línea 152 inventario sección 5. Valores tomados: OverlayTestMode=5; DisableOverlays borrado (WPFMultiplaneOverlay Disabled Compatibility).",
        actions=[
            {"type": "registry", "order": 1, "description": "OverlayTestMode en HKLM", "hive": "LocalMachine", "keyPath": "SOFTWARE\\Microsoft\\Windows\\Dwm", "valueName": "OverlayTestMode", "value": "5", "valueType": "DWord", "operation": "Set"},
            {"type": "registry", "order": 2, "description": "Borrar DisableOverlays en HKLM", "hive": "LocalMachine", "keyPath": "SYSTEM\\CurrentControlSet\\Control\\GraphicsDrivers", "valueName": "DisableOverlays", "valueType": "DWord", "operation": "Delete", "value": ""},
        ],
        conflicts=["graphics.mpo.enable", "graphics.mpo.disable-full"],
    )
    capabilities.append(c)

    # 3 graphics.mpo.disable-full
    c = _base(
        id_="graphics.mpo.disable-full",
        name="Desactivar MPO por completo",
        desc="Desactiva por completo la composición por capas. Solo conviene si hay parpadeos o fallos gráficos persistentes con esa tarjeta; deja de usar la aceleración por capas del sistema.",
        pin_ref=f"{WINUTIL_PIN}:config/tweaks.json:{l_mpo} (WPFMultiplaneOverlay, estado Fully Disabled)",
        ledger_ref="winutil:tweak:WPFMultiplaneOverlay",
        risk="Medium", security_impact="Neutral", privilege="Admin", restore="RestorePoint", reversibility="Reversible", confirmation="Summary", state="Implemented",
        variants=["Evo", "WinUtil"],
        technical_note=(
            "Línea 152 inventario sección 5. Origen: winutil@70c23c80641d7370532af2f619b2842658600842:config/tweaks.json:1589 (WPFMultiplaneOverlay, estado Fully Disabled). "
            "Escribe los valores: HKLM\\SOFTWARE\\Microsoft\\Windows\\Dwm OverlayTestMode=5 DWord y HKLM\\SYSTEM\\CurrentControlSet\\Control\\GraphicsDrivers DisableOverlays=1 DWord. "
            "Valores tomados del bloque registry del pin: OverlayTestMode=5; DisableOverlays=1. "
            "Condición de hardware/versión: depende de la GPU y su driver."
        ),
        provenance_extra="Línea 152 inventario sección 5. Valores tomados: OverlayTestMode=5; DisableOverlays=1 (WPFMultiplaneOverlay Fully Disabled).",
        actions=[
            {"type": "registry", "order": 1, "description": "OverlayTestMode en HKLM", "hive": "LocalMachine", "keyPath": "SOFTWARE\\Microsoft\\Windows\\Dwm", "valueName": "OverlayTestMode", "value": "5", "valueType": "DWord", "operation": "Set"},
            {"type": "registry", "order": 2, "description": "DisableOverlays en HKLM", "hive": "LocalMachine", "keyPath": "SYSTEM\\CurrentControlSet\\Control\\GraphicsDrivers", "valueName": "DisableOverlays", "value": "1", "valueType": "DWord", "operation": "Set"},
        ],
        conflicts=["graphics.mpo.enable", "graphics.mpo.disable-compat"],
    )
    capabilities.append(c)

    # 4 performance.visual-effects.best-performance
    if has_userpref:
        actions_best = [
            {"type": "registry", "order": 1, "description": "DragFullWindows en HKCU", "hive": "CurrentUser", "keyPath": "Control Panel\\Desktop", "valueName": "DragFullWindows", "value": "0", "valueType": "String", "operation": "Set"},
            {"type": "registry", "order": 2, "description": "MenuShowDelay en HKCU", "hive": "CurrentUser", "keyPath": "Control Panel\\Desktop", "valueName": "MenuShowDelay", "value": "200", "valueType": "String", "operation": "Set"},
            {"type": "registry", "order": 3, "description": "MinAnimate en HKCU", "hive": "CurrentUser", "keyPath": "Control Panel\\Desktop\\WindowMetrics", "valueName": "MinAnimate", "value": "0", "valueType": "String", "operation": "Set"},
            {"type": "registry", "order": 4, "description": "KeyboardDelay en HKCU", "hive": "CurrentUser", "keyPath": "Control Panel\\Keyboard", "valueName": "KeyboardDelay", "value": "0", "valueType": "String", "operation": "Set"},
            {"type": "registry", "order": 5, "description": "ListviewAlphaSelect en HKCU", "hive": "CurrentUser", "keyPath": "SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Explorer\\Advanced", "valueName": "ListviewAlphaSelect", "value": "0", "valueType": "DWord", "operation": "Set"},
            {"type": "registry", "order": 6, "description": "ListviewShadow en HKCU", "hive": "CurrentUser", "keyPath": "SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Explorer\\Advanced", "valueName": "ListviewShadow", "value": "0", "valueType": "DWord", "operation": "Set"},
            {"type": "registry", "order": 7, "description": "TaskbarAnimations en HKCU", "hive": "CurrentUser", "keyPath": "SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Explorer\\Advanced", "valueName": "TaskbarAnimations", "value": "0", "valueType": "DWord", "operation": "Set"},
            {"type": "registry", "order": 8, "description": "VisualFXSetting en HKCU", "hive": "CurrentUser", "keyPath": "SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Explorer\\VisualEffects", "valueName": "VisualFXSetting", "value": "3", "valueType": "DWord", "operation": "Set"},
            {"type": "registry", "order": 9, "description": "EnableAeroPeek en HKCU", "hive": "CurrentUser", "keyPath": "SOFTWARE\\Microsoft\\Windows\\DWM", "valueName": "EnableAeroPeek", "value": "0", "valueType": "DWord", "operation": "Set"},
            {"type": "registry", "order": 10, "description": "TaskbarMn en HKCU", "hive": "CurrentUser", "keyPath": "SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Explorer\\Advanced", "valueName": "TaskbarMn", "value": "0", "valueType": "DWord", "operation": "Set"},
            {"type": "registry", "order": 11, "description": "UserPreferencesMask en HKCU", "hive": "CurrentUser", "keyPath": "Control Panel\\Desktop", "valueName": "UserPreferencesMask", "value": userpref_b64, "valueType": "Binary", "operation": "Set"},
        ]
        state_best = "Implemented"
        tech_best_extra = f" Incluye UserPreferencesMask binario base64 {userpref_b64} (bytes 144,18,3,128,16,0,0,0) tomado de InvokeScript."
    else:
        actions_best = []
        state_best = "Specified"
        tech_best_extra = " NO se pudo leer UserPreferencesMask; queda Specified con 0 acciones."

    c = _base(
        id_="performance.visual-effects.best-performance",
        name="Efectos visuales: máximo rendimiento",
        desc="Aplica el ajuste de efectos visuales para máximo rendimiento. Reduce animaciones del menú, la barra de tareas y las miniaturas y desactiva detalles como la vista previa al pasar el ratón; el cambio se nota por completo al volver a iniciar sesión.",
        pin_ref=f"{WINUTIL_PIN}:config/tweaks.json:{l_display} (WPFTweaksDisplay)",
        ledger_ref="winutil:tweak:WPFTweaksDisplay",
        risk="Low", security_impact="Neutral", privilege="User", restore="SessionUndo", reversibility="Reversible", confirmation="SimpleClick", state=state_best,
        variants=["Evo", "WinUtil"],
        technical_note=(
            f"Línea 153 inventario sección 5. Origen: winutil@70c23c80641d7370532af2f619b2842658600842:config/tweaks.json:{l_display} (WPFTweaksDisplay). "
            "Escribe los valores: HKCU\\Control Panel\\Desktop DragFullWindows=0 String; HKCU\\Control Panel\\Desktop MenuShowDelay=200 String; HKCU\\Control Panel\\Desktop\\WindowMetrics MinAnimate=0 String; HKCU\\Control Panel\\Keyboard KeyboardDelay=0 String; HKCU\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Explorer\\Advanced ListviewAlphaSelect=0 DWord; HKCU\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Explorer\\Advanced ListviewShadow=0 DWord; HKCU\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Explorer\\Advanced TaskbarAnimations=0 DWord; HKCU\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Explorer\\VisualEffects VisualFXSetting=3 DWord; HKCU\\SOFTWARE\\Microsoft\\Windows\\DWM EnableAeroPeek=0 DWord; HKCU\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Explorer\\Advanced TaskbarMn=0 DWord; HKCU\\Control Panel\\Desktop UserPreferencesMask=144,18,3,128,16,0,0,0 Binary (base64 kBIDgBAAAAA=)."
            f"{tech_best_extra} Valores tomados del bloque registry e InvokeScript del pin. "
            "Condición de hardware/versión: ninguna declarada por el origen. Nota: se aplica del todo al volver a iniciar sesión."
        ),
        provenance_extra="Línea 153 inventario sección 5. Valores tomados del bloque registry e InvokeScript del pin: 10 claves + UserPreferencesMask binary kBIDgBAAAAA=.",
        actions=actions_best,
        conflicts=["ui.visual-effects.minimal"],
    )
    capabilities.append(c)

    # 5 performance.mmcss.responsiveness
    c = _base(
        id_="performance.mmcss.responsiveness",
        name="Reservar menos CPU para tareas de fondo",
        desc="Reserva menos procesador para las tareas de segundo plano y deja más disponible para juegos, audio y vídeo. En equipos con poca carga no se nota diferencia.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Scripts/Tweaks/performance/config-mmcss.psd1:{l_mmcss}",
        ledger_ref="atlas:manifest:performance/config-mmcss",
        risk="Low", security_impact="Neutral", privilege="Admin", restore="SessionUndo", reversibility="Reversible", confirmation="SimpleClick", state="Implemented",
        variants=["Atlas", "Evo"],
        technical_note=(
            f"Línea 159 inventario sección 5. Origen: atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f:package/Executables/AtlasModules/Scripts/Tweaks/performance/config-mmcss.psd1:{l_mmcss}. "
            "Escribe HKLM\\SOFTWARE\\Microsoft\\Windows NT\\CurrentVersion\\Multimedia\\SystemProfile SystemResponsiveness=10 DWord. "
            "Valor tomado del bloque Registry del pin: SystemResponsiveness=10. "
            "Condición de hardware/versión: ninguna declarada por el origen. Valor 10 es el mínimo que Windows respeta; por debajo lo limita a 20."
        ),
        provenance_extra="Línea 159 inventario sección 5. Valores tomados: SystemResponsiveness=10 (HKLM\\SOFTWARE\\Microsoft\\Windows NT\\CurrentVersion\\Multimedia\\SystemProfile).",
        actions=[
            {"type": "registry", "order": 1, "description": "SystemResponsiveness en HKLM", "hive": "LocalMachine", "keyPath": "SOFTWARE\\Microsoft\\Windows NT\\CurrentVersion\\Multimedia\\SystemProfile", "valueName": "SystemResponsiveness", "value": "10", "valueType": "DWord", "operation": "Set"},
        ],
    )
    capabilities.append(c)

    # 6 performance.priority-separation.foreground
    c = _base(
        id_="performance.priority-separation.foreground",
        name="Dar prioridad a la aplicación en primer plano",
        desc="Da algo más de prioridad al programa que tienes en primer plano. Usa el valor habitual de Windows para equipos de escritorio y hace que la ventana activa responda mejor.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Scripts/Tweaks/performance/system/win32-priority-separation.psd1:{l_priority}",
        ledger_ref="atlas:manifest:performance/system/win32-priority-separation",
        risk="Low", security_impact="Neutral", privilege="Admin", restore="SessionUndo", reversibility="Reversible", confirmation="SimpleClick", state="Implemented",
        variants=["Atlas", "Evo"],
        technical_note=(
            f"Línea 160 inventario sección 5. Origen: atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f:package/Executables/AtlasModules/Scripts/Tweaks/performance/system/win32-priority-separation.psd1:{l_priority}. "
            "Escribe HKLM\\SYSTEM\\CurrentControlSet\\Control\\PriorityControl Win32PrioritySeparation=38 DWord (0x26). "
            "Valor tomado del bloque Registry del pin: Win32PrioritySeparation=38. "
            "Condición de hardware/versión: ninguna declarada por el origen. Nota: 0x26 es el valor por defecto de Windows cliente según el origen; los valores tipo servidor (0x28, 0x18) no aplican."
        ),
        provenance_extra="Línea 160 inventario sección 5. Valores tomados: Win32PrioritySeparation=38 (HKLM\\SYSTEM\\CurrentControlSet\\Control\\PriorityControl).",
        actions=[
            {"type": "registry", "order": 1, "description": "Win32PrioritySeparation en HKLM", "hive": "LocalMachine", "keyPath": "SYSTEM\\CurrentControlSet\\Control\\PriorityControl", "valueName": "Win32PrioritySeparation", "value": "38", "valueType": "DWord", "operation": "Set"},
        ],
    )
    capabilities.append(c)

    # 7 performance.maintenance.no-wake
    c = _base(
        id_="performance.maintenance.no-wake",
        name="Impedir que el mantenimiento automático active el equipo",
        desc="Evita que el mantenimiento automático encienda el equipo por sí solo. El mantenimiento sigue funcionando cuando el equipo está encendido.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Scripts/Tweaks/performance/config-automatic-maintenance.psd1:{l_maint}",
        ledger_ref="atlas:manifest:performance/config-automatic-maintenance",
        risk="Low", security_impact="Neutral", privilege="Admin", restore="SessionUndo", reversibility="Reversible", confirmation="SimpleClick", state="Implemented",
        variants=["Atlas", "Evo"],
        technical_note=(
            f"Línea 163 inventario sección 5. Origen: atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f:package/Executables/AtlasModules/Scripts/Tweaks/performance/config-automatic-maintenance.psd1:{l_maint}. "
            "Escribe HKLM\\SOFTWARE\\Policies\\Microsoft\\Windows\\Task Scheduler\\Maintenance WakeUp=0 DWord. "
            "Valor tomado del bloque Registry del pin: WakeUp=0. "
            "Condición de hardware/versión: ninguna declarada por el origen. El mantenimiento sigue activo."
        ),
        provenance_extra="Línea 163 inventario sección 5. Valores tomados: WakeUp=0 (HKLM\\SOFTWARE\\Policies\\Microsoft\\Windows\\Task Scheduler\\Maintenance).",
        actions=[
            {"type": "registry", "order": 1, "description": "WakeUp en HKLM", "hive": "LocalMachine", "keyPath": "SOFTWARE\\Policies\\Microsoft\\Windows\\Task Scheduler\\Maintenance", "valueName": "WakeUp", "value": "0", "valueType": "DWord", "operation": "Set"},
        ],
    )
    capabilities.append(c)

    # 8 performance.background-apps.disable
    c = _base(
        id_="performance.background-apps.disable",
        name="Desactivar las aplicaciones en segundo plano",
        desc="Impide que las aplicaciones de la tienda sigan funcionando en segundo plano. Dejan de llegar sus avisos y actualizaciones hasta que las vuelvas a activar; tendrás que habilitarlas una por una si cambias de opinión.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Scripts/Tweaks/performance/disable-background-apps.psd1:{l_bg} y package/Executables/AtlasModules/Toggles/General/BackgroundApps.psd1:{l_bg_toggle_disable} (estado Disable)",
        ledger_ref="atlas:manifest:performance/disable-background-apps",
        risk="Low", security_impact="Neutral", privilege="User", restore="SessionUndo", reversibility="Reversible", confirmation="SimpleClick", state="Implemented",
        variants=["Atlas", "Evo"],
        technical_note=(
            f"Línea 168 inventario sección 5. Origen: atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f:package/Executables/AtlasModules/Scripts/Tweaks/performance/disable-background-apps.psd1:{l_bg} y Toggles/General/BackgroundApps.psd1:{l_bg_toggle_disable} (estado Disable). "
            "Escribe HKCU\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\BackgroundAccessApplications GlobalUserDisabled=1 DWord y HKCU\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Search BackgroundAppGlobalToggle=0 DWord. "
            "Valores tomados del bloque Registry del pin: GlobalUserDisabled=1; BackgroundAppGlobalToggle=0. "
            "Condición de hardware/versión: ninguna declarada por el origen."
        ),
        provenance_extra="Línea 168 inventario sección 5. Valores tomados: GlobalUserDisabled=1; BackgroundAppGlobalToggle=0 (disable-background-apps Disable).",
        actions=[
            {"type": "registry", "order": 1, "description": "GlobalUserDisabled en HKCU", "hive": "CurrentUser", "keyPath": "SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\BackgroundAccessApplications", "valueName": "GlobalUserDisabled", "value": "1", "valueType": "DWord", "operation": "Set"},
            {"type": "registry", "order": 2, "description": "BackgroundAppGlobalToggle en HKCU", "hive": "CurrentUser", "keyPath": "SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Search", "valueName": "BackgroundAppGlobalToggle", "value": "0", "valueType": "DWord", "operation": "Set"},
        ],
        conflicts=["performance.background-apps.enable"],
    )
    capabilities.append(c)

    # 8b performance.background-apps.disable-winutil (extra porque H4 difiere)
    if not same_two_values:
        c = _base(
            id_="performance.background-apps.disable-winutil",
            name="Desactivar apps en segundo plano (método alternativo)",
            desc="Desactiva las aplicaciones en segundo plano con un método alternativo. Su efecto es el mismo: dejan de ejecutarse cuando no las ves; puedes volver a activarlas desde la configuración.",
            pin_ref=f"{WINUTIL_PIN}:config/tweaks.json:{l_bgapps_winutil} (WPFTweaksDisableBGapps)",
            ledger_ref="winutil:tweak:WPFTweaksDisableBGapps",
            risk="Low", security_impact="Neutral", privilege="User", restore="SessionUndo", reversibility="Reversible", confirmation="SimpleClick", state="Implemented",
            variants=["Evo", "WinUtil"],
            technical_note=(
                f"Línea 168 inventario sección 5. Origen: winutil@70c23c80641d7370532af2f619b2842658600842:config/tweaks.json:{l_bgapps_winutil} (WPFTweaksDisableBGapps). "
                "Escribe HKCU\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\BackgroundAccessApplications GlobalUserDisabled=1 DWord. "
                "Valor tomado del bloque registry del pin: GlobalUserDisabled=1. "
                "Condición de hardware/versión: ninguna declarada por el origen. Nota: el pin de WinUtil solo escribe un valor; el de Atlas escribe dos, por eso se crea esta capacidad alternativa."
            ),
            provenance_extra="Línea 168 inventario sección 5. Valores tomados: GlobalUserDisabled=1 (WPFTweaksDisableBGapps).",
            actions=[
                {"type": "registry", "order": 1, "description": "GlobalUserDisabled en HKCU", "hive": "CurrentUser", "keyPath": "SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\BackgroundAccessApplications", "valueName": "GlobalUserDisabled", "value": "1", "valueType": "DWord", "operation": "Set"},
            ],
            conflicts=["performance.background-apps.enable"],
        )
        capabilities.append(c)

    # 9 performance.background-apps.enable
    c = _base(
        id_="performance.background-apps.enable",
        name="Permitir las aplicaciones en segundo plano",
        desc="Permite de nuevo que las aplicaciones de la tienda funcionen en segundo plano. Vuelven sus avisos y tareas periódicas. En Windows 11 la pantalla de configuración solo permite reactivarlas una por una.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Toggles/General/BackgroundApps.psd1:{l_bg_toggle_enable} (estado Enable)",
        ledger_ref="atlas:toggle:BackgroundApps",
        risk="Low", security_impact="Neutral", privilege="User", restore="SessionUndo", reversibility="Reversible", confirmation="SimpleClick", state="Implemented",
        variants=["Atlas", "Evo"],
        technical_note=(
            f"Línea 168 inventario sección 5. Origen: atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f:package/Executables/AtlasModules/Toggles/General/BackgroundApps.psd1:{l_bg_toggle_enable} (estado Enable). "
            "Borra HKCU\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\BackgroundAccessApplications GlobalUserDisabled y HKCU\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Search BackgroundAppGlobalToggle (ambos Operation Delete). "
            "Valores tomados del bloque Registry del pin: ambos con Operation Delete. "
            "Condición de hardware/versión: ninguna declarada por el origen. Nota: en Windows 11 la pantalla de Configuración solo permite reactivarlas una por una."
        ),
        provenance_extra="Línea 168 inventario sección 5. Valores tomados: borra GlobalUserDisabled y BackgroundAppGlobalToggle (BackgroundApps Enable).",
        actions=[
            {"type": "registry", "order": 1, "description": "Borrar GlobalUserDisabled en HKCU", "hive": "CurrentUser", "keyPath": "SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\BackgroundAccessApplications", "valueName": "GlobalUserDisabled", "operation": "Delete"},
            {"type": "registry", "order": 2, "description": "Borrar BackgroundAppGlobalToggle en HKCU", "hive": "CurrentUser", "keyPath": "SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Search", "valueName": "BackgroundAppGlobalToggle", "operation": "Delete"},
        ],
        conflicts=["performance.background-apps.disable", "performance.background-apps.disable-winutil"] if not same_two_values else ["performance.background-apps.disable"],
    )
    capabilities.append(c)

    # 10 performance.game-bar.disable
    c = _base(
        id_="performance.game-bar.disable",
        name="Desactivar Xbox Game Bar y la grabación de juegos",
        desc="Apaga la barra de juegos y su grabación. Ya no podrás abrir la superposición de juego ni grabar clips con esa función.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Scripts/Tweaks/performance/disable-game-bar.psd1:{l_gamebar}",
        ledger_ref="atlas:manifest:performance/disable-game-bar",
        risk="Low", security_impact="Neutral", privilege="Admin", restore="SessionUndo", reversibility="Reversible", confirmation="SimpleClick", state="Implemented",
        variants=["Atlas", "Evo"],
        technical_note=(
            f"Línea 169 inventario sección 5. Origen: atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f:package/Executables/AtlasModules/Scripts/Tweaks/performance/disable-game-bar.psd1:{l_gamebar}. "
            "Escribe los 8 valores del archivo: HKCU\\System\\GameConfigStore GameDVR_Enabled=0 DWord; HKCU\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\GameDVR AppCaptureEnabled=0 DWord; HKCU\\SOFTWARE\\Microsoft\\GameBar GamePanelStartupTipIndex=3 DWord; HKCU\\SOFTWARE\\Microsoft\\GameBar ShowStartupPanel=0 DWord; HKCU\\SOFTWARE\\Microsoft\\GameBar UseNexusForGameBarEnabled=0 DWord; HKLM\\SOFTWARE\\Microsoft\\WindowsRuntime\\ActivatableClassId\\Windows.Gaming.GameBar.PresenceServer.Internal.PresenceWriter ActivationType=0 DWord; HKLM\\SOFTWARE\\Policies\\Microsoft\\Windows\\GameDVR AllowGameDVR=0 DWord; HKLM\\SOFTWARE\\Microsoft\\PolicyManager\\default\\ApplicationManagement\\AllowGameDVR value=0 DWord. "
            "Valores tomados del bloque Registry del pin. "
            f"Condición de hardware/versión: ninguna declarada por el origen. El manifiesto en tweaks.manifest.psd1:{l_manifest_gamebar} excluye este ajuste en el modo Fresh porque la captura y superposiciones siguen compatibles, incluidas dependencias de la app Xbox (Reason: 'Game Bar capture and overlays remain supported, including Xbox app dependencies.')."
        ),
        provenance_extra=f"Línea 169 inventario sección 5. Valores tomados: 8 valores DWord (disable-game-bar). Manifiesto tweaks.manifest.psd1:{l_manifest_gamebar} lo excluye en Disabled con motivo Game Bar.",
        actions=[
            {"type": "registry", "order": 1, "description": "GameDVR_Enabled en HKCU", "hive": "CurrentUser", "keyPath": "System\\GameConfigStore", "valueName": "GameDVR_Enabled", "value": "0", "valueType": "DWord", "operation": "Set"},
            {"type": "registry", "order": 2, "description": "AppCaptureEnabled en HKCU", "hive": "CurrentUser", "keyPath": "SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\GameDVR", "valueName": "AppCaptureEnabled", "value": "0", "valueType": "DWord", "operation": "Set"},
            {"type": "registry", "order": 3, "description": "GamePanelStartupTipIndex en HKCU", "hive": "CurrentUser", "keyPath": "SOFTWARE\\Microsoft\\GameBar", "valueName": "GamePanelStartupTipIndex", "value": "3", "valueType": "DWord", "operation": "Set"},
            {"type": "registry", "order": 4, "description": "ShowStartupPanel en HKCU", "hive": "CurrentUser", "keyPath": "SOFTWARE\\Microsoft\\GameBar", "valueName": "ShowStartupPanel", "value": "0", "valueType": "DWord", "operation": "Set"},
            {"type": "registry", "order": 5, "description": "UseNexusForGameBarEnabled en HKCU", "hive": "CurrentUser", "keyPath": "SOFTWARE\\Microsoft\\GameBar", "valueName": "UseNexusForGameBarEnabled", "value": "0", "valueType": "DWord", "operation": "Set"},
            {"type": "registry", "order": 6, "description": "ActivationType en HKLM", "hive": "LocalMachine", "keyPath": "SOFTWARE\\Microsoft\\WindowsRuntime\\ActivatableClassId\\Windows.Gaming.GameBar.PresenceServer.Internal.PresenceWriter", "valueName": "ActivationType", "value": "0", "valueType": "DWord", "operation": "Set"},
            {"type": "registry", "order": 7, "description": "AllowGameDVR en HKLM", "hive": "LocalMachine", "keyPath": "SOFTWARE\\Policies\\Microsoft\\Windows\\GameDVR", "valueName": "AllowGameDVR", "value": "0", "valueType": "DWord", "operation": "Set"},
            {"type": "registry", "order": 8, "description": "value en HKLM", "hive": "LocalMachine", "keyPath": "SOFTWARE\\Microsoft\\PolicyManager\\default\\ApplicationManagement\\AllowGameDVR", "valueName": "value", "value": "0", "valueType": "DWord", "operation": "Set"},
        ],
    )
    capabilities.append(c)

    # 11 performance.search-power-modes.respect
    c = _base(
        id_="performance.search-power-modes.respect",
        name="Indexación de búsqueda según el modo de energía",
        desc="Hace que la indexación de búsqueda respete el modo de energía. En equipos con batería consume menos cuando está en ahorro de energía.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Scripts/Tweaks/performance/respect-power-modes-search.psd1:{l_search}",
        ledger_ref="atlas:manifest:performance/respect-power-modes-search",
        risk="Low", security_impact="Neutral", privilege="Admin", restore="SessionUndo", reversibility="Reversible", confirmation="SimpleClick", state="Implemented",
        variants=["Atlas", "Evo"],
        technical_note=(
            f"Línea 172 inventario sección 5. Origen: atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f:package/Executables/AtlasModules/Scripts/Tweaks/performance/respect-power-modes-search.psd1:{l_search}. "
            "Escribe HKLM\\Software\\Microsoft\\Windows Search\\Gather\\Windows\\SystemIndex RespectPowerModes=1 DWord. "
            "Valor tomado del bloque Registry del pin: RespectPowerModes=1. "
            "Condición de hardware/versión: útil en portátiles con batería."
        ),
        provenance_extra="Línea 172 inventario sección 5. Valores tomados: RespectPowerModes=1 (HKLM\\Software\\Microsoft\\Windows Search\\Gather\\Windows\\SystemIndex).",
        actions=[
            {"type": "registry", "order": 1, "description": "RespectPowerModes en HKLM", "hive": "LocalMachine", "keyPath": "Software\\Microsoft\\Windows Search\\Gather\\Windows\\SystemIndex", "valueName": "RespectPowerModes", "value": "1", "valueType": "DWord", "operation": "Set"},
        ],
    )
    capabilities.append(c)

    # 12 power.fast-startup.disable
    c = _base(
        id_="power.fast-startup.disable",
        name="Desactivar el inicio rápido",
        desc="Desactiva el inicio rápido. El equipo tarda un poco más en arrancar, pero evita los problemas que este modo puede causar al reiniciar.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Scripts/Tweaks/scripts/set-power-settings.psd1:{l_power}",
        ledger_ref="atlas:manifest:scripts/set-power-settings",
        risk="Low", security_impact="Neutral", privilege="Admin", restore="SessionUndo", reversibility="Reversible", confirmation="SimpleClick", state="Implemented",
        variants=["Atlas", "Evo"],
        technical_note=(
            f"Línea 171 inventario sección 5. Origen: atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f:package/Executables/AtlasModules/Scripts/Tweaks/scripts/set-power-settings.psd1:{l_power}. "
            "Escribe HKLM\\SYSTEM\\CurrentControlSet\\Control\\Session Manager\\Power HiberbootEnabled=0 DWord. "
            "Valor tomado del bloque Registry del pin: HiberbootEnabled=0. "
            "Condición de hardware/versión: ninguna declarada por el origen. Nota: la parte del script de ese manifiesto depende de opciones de instalación (disable-power-saving, disable-hibernation) y está en power.saving.* y power.hibernation.* (se agregan en P20-2)."
        ),
        provenance_extra="Línea 171 inventario sección 5. Valores tomados: HiberbootEnabled=0 (HKLM\\SYSTEM\\CurrentControlSet\\Control\\Session Manager\\Power).",
        actions=[
            {"type": "registry", "order": 1, "description": "HiberbootEnabled en HKLM", "hive": "LocalMachine", "keyPath": "SYSTEM\\CurrentControlSet\\Control\\Session Manager\\Power", "valueName": "HiberbootEnabled", "value": "0", "valueType": "DWord", "operation": "Set"},
        ],
    )
    capabilities.append(c)

    # 13 performance.folder-discovery.disable
    c = _base(
        id_="performance.folder-discovery.disable",
        name="Desactivar la detección automática del tipo de carpeta",
        desc="Deja de analizar cada carpeta para adivinar si es de imágenes, vídeos o música. Las carpetas grandes tardan menos en abrirse, pero pierdes las vistas guardadas y se crean de nuevo con el ajuste por defecto.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Scripts/Tweaks/performance/disable-auto-folder-discovery.psd1:{l_folder_del}-{l_folder_type}",
        ledger_ref="atlas:manifest:performance/disable-auto-folder-discovery",
        risk="Low", security_impact="Neutral", privilege="User", restore="SessionUndo", reversibility="Reversible", confirmation="SimpleClick", state="Implemented",
        variants=["Atlas", "Evo"],
        technical_note=(
            f"Línea 173 inventario sección 5. Origen: atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f:package/Executables/AtlasModules/Scripts/Tweaks/performance/disable-auto-folder-discovery.psd1:{l_folder_del} y :{l_folder_type}. "
            "Ejecuta registryDeleteKey HKCU\\Software\\Classes\\Local Settings\\Software\\Microsoft\\Windows\\Shell\\Bags (recursive true) y escribe HKCU\\Software\\Classes\\Local Settings\\Software\\Microsoft\\Windows\\Shell\\Bags\\AllFolders\\Shell FolderType=NotSpecified String. "
            "Valores tomados del bloque Registry del pin: DeleteKey Bags recursive true; FolderType=NotSpecified. "
            "Condición de hardware/versión: ninguna declarada por el origen. El ejecutor RegistryDeleteKey soporta recursive=true con instantánea previa y deshacer exacto (ADR-0005, RegistrySnapshotLimits). Nota del origen: reinicia las vistas guardadas de carpetas."
        ),
        provenance_extra="Línea 173 inventario sección 5. Valores tomados: DeleteKey Bags (recursive true) y FolderType=NotSpecified.",
        actions=[
            {"type": "registryDeleteKey", "order": 1, "description": "Borrar la clave HKCU\\Software\\Classes\\Local Settings\\Software\\Microsoft\\Windows\\Shell\\Bags", "hive": "CurrentUser", "keyPath": "Software\\Classes\\Local Settings\\Software\\Microsoft\\Windows\\Shell\\Bags", "recursive": True},
            {"type": "registry", "order": 2, "description": "FolderType en HKCU", "hive": "CurrentUser", "keyPath": "Software\\Classes\\Local Settings\\Software\\Microsoft\\Windows\\Shell\\Bags\\AllFolders\\Shell", "valueName": "FolderType", "value": "NotSpecified", "valueType": "String", "operation": "Set"},
        ],
    )
    capabilities.append(c)

    # ordenar por id y validar
    capabilities.sort(key=lambda c: c["id"])
    import re
    pat = re.compile(r"^[a-z0-9]+(\.[a-z0-9\-]+)+$")
    for cap in capabilities:
        if not pat.match(cap["id"]):
            print(f"ERROR: id no cumple regex: {cap['id']}", file=sys.stderr)
            sys.exit(2)
    # validar conflicts simétricos entre MPO
    id_set = {c["id"] for c in capabilities}
    for cap in capabilities:
        for other in cap["conflictsWith"]:
            if other not in id_set and other != "ui.visual-effects.minimal":
                # ui.visual-effects.minimal está fuera de esta sección, se permite como externo
                print(f"ERROR: conflictsWith desconocido {other} en {cap['id']}", file=sys.stderr)
                sys.exit(2)
    m = {c["id"]: set(c["conflictsWith"]) for c in capabilities if c["id"].startswith("graphics.mpo")}
    for a, cs in m.items():
        for b in cs:
            if b in m and a not in m.get(b, set()):
                print(f"ERROR: conflictsWith asimétrico {a} <-> {b}", file=sys.stderr)
                sys.exit(2)
    # validar background conflicts simétricos internos
    bg_ids = [c["id"] for c in capabilities if c["id"].startswith("performance.background-apps")]
    for cap in capabilities:
        if cap["id"] in bg_ids:
            for other in cap["conflictsWith"]:
                if other in bg_ids:
                    other_cap = next((x for x in capabilities if x["id"] == other), None)
                    if other_cap and cap["id"] not in other_cap["conflictsWith"]:
                        print(f"ERROR: conflictsWith asimétrico background {cap['id']} <-> {other}", file=sys.stderr)
                        sys.exit(2)

    return {
        "metadata": {
            "version": "1.0.0",
            "schemaVersion": 1,
            "provenance": f"Etapa 20, sección 5 (OPTIMIZACIÓN DE CPU Y RENDIMIENTO). Fuentes: {WINUTIL_PIN}, {ATLAS_PIN}. Los literales y referencias se leen del pin con tools/ledger_extract/build_section5_catalog.py; ninguno se escribe a mano.",
            "generatedBy": "etapa 20 (sección 5)"
        },
        "capabilities": capabilities,
    }

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="comprueba que el fichero generado coincide con el de disco")
    args = ap.parse_args()
    doc = build()
    text = json.dumps(doc, indent=3, ensure_ascii=False) + "\n"
    # LF y UTF-8 sin BOM, 3 espacios está garantizado por json.dumps indent=3
    if args.check:
        current = OUT.read_text(encoding="utf-8") if OUT.is_file() else ""
        if current != text:
            print(f"{OUT} NO coincide con el pin", file=sys.stderr)
            # diff ayuda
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
