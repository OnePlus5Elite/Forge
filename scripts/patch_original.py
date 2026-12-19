#!/usr/bin/env python3
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
REPO = Path(__file__).resolve().parent.parent

RES = ROOT / 'res'
DRAWABLE = RES / 'drawable-nodpi'
for d in (RES, DRAWABLE):
    d.mkdir(parents=True, exist_ok=True)

logo = REPO / 'logo_forge.png'
for name in ('ic_launcher_art.png', 'logo_hefesto.png', 'logo_hefesto_yunque.png'):
    shutil.copy2(logo, DRAWABLE / name)

strings = ROOT / 'res/values/strings.xml'
if strings.exists():
    s = strings.read_text()
    s = s.replace('<string name="app_name">Hefesto</string>', '<string name="app_name">Forge</string>')
    strings.write_text(s)

manifest = ROOT / 'AndroidManifest.xml'
if manifest.exists():
    m = manifest.read_text()
    m = m.replace('package="com.ortiz.droidagent"', 'package="com.forge.better.hefesto"', 1)
    m = m.replace('android:name="com.ortiz.droidagent.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION"', 'android:name="com.forge.better.hefesto.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION"')
    m = m.replace('android:permission="com.ortiz.droidagent.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION"', 'android:permission="com.forge.better.hefesto.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION"')
    m = m.replace('android:authorities="com.ortiz.droidagent.files"', 'android:authorities="com.forge.better.hefesto.files"')
    m = m.replace('android:authorities="com.ortiz.droidagent.provider"', 'android:authorities="com.forge.better.hefesto.provider"', 1)
    m = m.replace('android:authorities="com.ortiz.droidagent.androidx-startup"', 'android:authorities="com.forge.better.hefesto.androidx-startup"', 1)
    m = m.replace('android:authorities="com.ortiz.droidagent.firebaseinitprovider"', 'android:authorities="com.forge.better.hefesto.firebaseinitprovider"', 1)
    manifest.write_text(m)

apktool_yml = ROOT / 'apktool.yml'
if apktool_yml.exists():
    y = apktool_yml.read_text()
    if 'versionName: 2.0' not in y:
        lines = []
        replaced = False
        for line in y.splitlines():
            if line.startswith('  versionName:') and not replaced:
                lines.append('  versionName: 2.0')
                replaced = True
            else:
                lines.append(line)
        y = '\n'.join(lines) + ('\n' if y.endswith('\n') else '')
        apktool_yml.write_text(y)

# --- Agora catalog: add npm toolchain entries (real install via Node/npm) ---
indice_path = ROOT / 'unknown/agora/indice.json'
tools_path = REPO / 'scripts/agora_npm_tools.json'
if indice_path.exists() and tools_path.exists():
    data = json.loads(indice_path.read_text())
    tools = json.loads(tools_path.read_text())
    fichas = data.get('fichas', [])
    ids = {f.get('id') for f in fichas if isinstance(f, dict)}
    added = 0
    for tool in tools:
        tid = tool.get('id')
        if tid and tid not in ids:
            fichas.append(tool)
            ids.add(tid)
            added += 1
    data['fichas'] = fichas
    indice_path.write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':')))
    print(f'agora_npm_tools: added={added} total={len(fichas)}')
else:
    print(f'agora_npm_tools: skipped (indice={indice_path.exists()} tools={tools_path.exists()})')

replacements = {
    'https://hefesto-96k.pages.dev': 'https://oneplus5elite.github.io/Forge',
    'https://github.com/ortiz1022009/Hefesto': 'https://github.com/OnePlus5Elite/Forge',
    'https://api.github.com/repos/ortiz1022009/Hefesto/actions/workflows/build.yml/runs?per_page=1': 'https://api.github.com/repos/OnePlus5Elite/Forge/actions/workflows/build.yml/runs?per_page=1',
    'com.ortiz.droidagent.EXPORT_DONE': 'com.forge.better.hefesto.EXPORT_DONE',
    'com.ortiz.droidagent.EXPORT_FAILED': 'com.forge.better.hefesto.EXPORT_FAILED',
    'com.ortiz.droidagent.EXPORT_CANCELLED': 'com.forge.better.hefesto.EXPORT_CANCELLED',
    'com.ortiz.droidagent.EXPORT_PROGRESS': 'com.forge.better.hefesto.EXPORT_PROGRESS',
    'com.ortiz.droidagent.EXPORT_LOG': 'com.forge.better.hefesto.EXPORT_LOG',
    'com.ortiz.droidagent.GODOT_EXPORT_PROGRESS': 'com.forge.better.hefesto.GODOT_EXPORT_PROGRESS',
    'com.ortiz.droidagent.GODOT_EXPORT_LOG': 'com.forge.better.hefesto.GODOT_EXPORT_LOG',
    'com.ortiz.droidagent.GODOT_EXPORT_DONE': 'com.forge.better.hefesto.GODOT_EXPORT_DONE',
    'com.ortiz.droidagent.GODOT_EXPORT_FAILED': 'com.forge.better.hefesto.GODOT_EXPORT_FAILED',
    'com.ortiz.droidagent.GODOT_EXPORT_CANCELLED': 'com.forge.better.hefesto.GODOT_EXPORT_CANCELLED',
    'com.ortiz.droidagent.BLENDER_EXPORT_PROGRESS': 'com.forge.better.hefesto.BLENDER_EXPORT_PROGRESS',
    'com.ortiz.droidagent.BLENDER_EXPORT_LOG': 'com.forge.better.hefesto.BLENDER_EXPORT_LOG',
    'com.ortiz.droidagent.DETENER': 'com.forge.better.hefesto.DETENER',
    'com.ortiz.droidagent.DETENER_SI': 'com.forge.better.hefesto.DETENER_SI',
    'com.ortiz.droidagent.DETENER_NO': 'com.forge.better.hefesto.DETENER_NO',
    'com.ortiz.droidagent.VOZ_PARA': 'com.forge.better.hefesto.VOZ_PARA',
    'com.ortiz.droidagent.VOZ_SIGUE': 'com.forge.better.hefesto.VOZ_SIGUE',
    'com.ortiz.droidagent.VOZ_PAUSA': 'com.forge.better.hefesto.VOZ_PAUSA',
}

smali_root = ROOT / 'smali'
count = 0
for path in smali_root.rglob('*.smali'):
    text = path.read_text()
    new = text
    for a, b in replacements.items():
        if a in new:
            new = new.replace(a, b)
    if 'Hefesto' in new:
        lines = []
        changed = False
        for line in new.splitlines(keepends=True):
            if 'const-string' in line and 'Hefesto' in line:
                line2 = line.replace('Hefesto', 'Forge')
                if line2 != line:
                    line = line2
                    changed = True
            lines.append(line)
        if changed:
            new = ''.join(lines)
    # Fix in-app version shown in UI (hardcoded "1.0.9" const-strings).
    # Do not touch non-string metadata except explicit const-string values.
    if '"1.0.9"' in new and 'const-string' in new:
        lines = []
        changed = False
        for line in new.splitlines(keepends=True):
            if 'const-string' in line and '"1.0.9"' in line:
                line2 = line.replace('"1.0.9"', '"2.0"')
                if line2 != line:
                    line = line2
                    changed = True
            lines.append(line)
        if changed:
            new = ''.join(lines)
    # Fix OpenCode log level: upstream passes --log-level ERROR but opencode expects lowercase (e.g. error).
    if path.as_posix().endswith('smali/U1/l1.smali') and 'const-string v11, "ERROR"' in new:
        new = new.replace('const-string v11, "ERROR"', 'const-string v11, "error"', 1)
    if new != text:
        path.write_text(new)
        count += 1

print(f'patched smali files: {count}')
