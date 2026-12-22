#!/usr/bin/env python3
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
REPO = Path(__file__).resolve().parent.parent
AGORA_FORCE_GROUPS = {'red', 'database', 'seguridad', 'documentacion', 'devops', 'interfaz', 'motores', 'pruebas'}
RU_TEXT_PATH = REPO / 'scripts/agora_ru.json'
RU_TEXT = json.loads(RU_TEXT_PATH.read_text(encoding='utf-8')) if RU_TEXT_PATH.exists() else {}


def ru_text(value):
    return RU_TEXT.get(value, value) if isinstance(value, str) else value

RES = ROOT / 'res'
DRAWABLE = RES / 'drawable-nodpi'
for d in (RES, DRAWABLE):
    d.mkdir(parents=True, exist_ok=True)

logo = REPO / 'logo_forge.png'
for name in ('ic_launcher_art.png', 'ic_launcher_art_viejo.png', 'ic_launcher_art_yunque.png', 'logo_hefesto.png', 'logo_hefesto_yunque.png'):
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

# --- Agora catalog: add npm toolchain entries (real install via Node/npm) + extra non-npm entries ---
indice_path = ROOT / 'unknown/agora/indice.json'
tools_path = REPO / 'scripts/agora_npm_tools.json'
extra_path = REPO / 'scripts/agora_extra_tools.json'
if indice_path.exists() and (tools_path.exists() or extra_path.exists()):
    data = json.loads(indice_path.read_text())
    tools = []
    if tools_path.exists():
        tools.extend(json.loads(tools_path.read_text()))
    if extra_path.exists():
        tools.extend(json.loads(extra_path.read_text()))
    fichas = data.get('fichas', [])
    ids = {f.get('id') for f in fichas if isinstance(f, dict)}
    added = 0
    forced = 0
    by_id = {f.get('id'): f for f in fichas if isinstance(f, dict)}
    for tool in tools:
        tid = tool.get('id')
        if not tid:
            continue
        cur = by_id.get(tid)
        if cur is None:
            fichas.append(tool)
            by_id[tid] = tool
            added += 1
            continue
        ins = tool.get('instalacion')
        if isinstance(ins, dict):
            cur_ins = cur.get('instalacion')
            if not isinstance(cur_ins, dict):
                cur['instalacion'] = ins
            else:
                for k, v in ins.items():
                    if v is None:
                        continue
                    if isinstance(v, str) and v == '' and isinstance(cur_ins.get(k), str) and cur_ins.get(k) != '':
                        continue
                    if cur_ins.get(k) != v:
                        cur_ins[k] = v
        for k in ('lema', 'nota', 'acabado', 'versionReal', 'proporciona', 'ejemplos', 'escena'):
            v = tool.get(k)
            if v is not None and v != '' and v != [] and v != {} and cur.get(k) != v:
                if cur.get(k) in (None, '', [], {}):
                    cur[k] = v
        cur_ins = cur.get('instalacion')
        if isinstance(cur_ins, dict) and cur_ins.get('grupo') in AGORA_FORCE_GROUPS and tid != 'toolchain:tokei':
            v = tool.get('nota')
            if isinstance(v, str) and v and cur.get('nota') != v:
                cur['nota'] = v
                forced += 1
    for ficha in fichas:
        if not isinstance(ficha, dict):
            continue
        for key in ('lema', 'nota', 'info', 'subtitulo'):
            if isinstance(ficha.get(key), str):
                ficha[key] = ru_text(ficha[key])
        ins = ficha.get('instalacion')
        if isinstance(ins, dict):
            for key in ('subtitulo', 'info'):
                if isinstance(ins.get(key), str):
                    ins[key] = ru_text(ins[key])
    data['fichas'] = fichas
    indice_path.write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':')))
    print(f'agora_tools: added={added} forced_nota={forced} total={len(fichas)}')
    icons_src = REPO / 'scripts/agora_icons'
    icons_dst = ROOT / 'unknown/agora/icons'
    if icons_src.exists():
        icons_dst.mkdir(parents=True, exist_ok=True)
        copied = 0
        for svg in icons_src.glob('*.svg'):
            dst = icons_dst / svg.name
            if not dst.exists() or dst.read_bytes() != svg.read_bytes():
                shutil.copy2(svg, dst)
                copied += 1
        print(f'agora_icons: copied={copied} total={len(list(icons_src.glob("*.svg")))}')
else:
    print(f'agora_tools: skipped (indice={indice_path.exists()} tools={tools_path.exists()} extra={extra_path.exists()})')

p_smali = ROOT / 'smali/W1/P.smali'
if p_smali.exists():
    t = p_smali.read_text()
    guard = '    iget-object v1, v0, LW1/I;->c:LW1/T;\n\n    if-nez v1, :cond_0\n\n    sget-object v0, Ld2/w;->d:Ld2/w;\n\n    return-object v0\n\n    :cond_0'
    if guard in t:
        p_smali.write_text(t.replace(guard, '    :cond_0', 1))
        print('agora catalog entries: enabled bundled install scripts')

replacements = {
    'https://hefesto-96k.pages.dev': 'https://oneplus5elite.github.io/Forge',
    'https://ortiz1022009.github.io/Hefesto': 'https://oneplus5elite.github.io/Forge',
    'https://ortiz1022009.github.io/Forge': 'https://oneplus5elite.github.io/Forge',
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
    if path.as_posix().endswith('smali/W1/v0.smali'):
        new = new.replace(
            'const-string v2, "nameserver 8.8.8.8\\nnameserver 1.1.1.1\\n"',
            'const-string v2, "nameserver 223.5.5.5\\nnameserver 119.29.29.29\\nnameserver 8.8.8.8\\nnameserver 8.8.4.4\\noptions timeout:2 attempts:1\\n"',
        )
    # Chromium (hefesto_pagina): make install more robust on proot/low-memory devices.
    if path.as_posix().endswith('smali/W1/k1.smali') and 'playwright-core install chromium' in new:
        old_block = r'''NAVEGADOR_CODIGO=0\nPLAYWRIGHT_BROWSERS_PATH=/opt/hefesto/navegador playwright-core install chromium > /tmp/hefesto-chromium.log 2>&1 || NAVEGADOR_CODIGO=$?\ntail -3 /tmp/hefesto-chromium.log || true\nHAY_NAVEGADOR=no\nif find /opt/hefesto/navegador -type f -name chrome -print -quit 2>/dev/null | grep -q .; then HAY_NAVEGADOR=si; fi\nif find /opt/hefesto/navegador -type f -name headless_shell -print -quit 2>/dev/null | grep -q .; then HAY_NAVEGADOR=si; fi\nif [ \"$HAY_NAVEGADOR\" != \"si\" ]; then\n  if [ \"$NAVEGADOR_CODIGO\" != \"0\" ]; then\n    echo \"ERROR: no se pudo bajar Chromium: el instalador fall\u00f3 (c\u00f3digo $NAVEGADOR_CODIGO).\"\n    echo \"Lo \u00faltimo que dijo:\"\n    tail -6 /tmp/hefesto-chromium.log 2>/dev/null || true\n    echo \"No es la red: suele ser falta de espacio (Chromium ocupa \u2248 420 MB) o que proot no puede arrancar el binario en este Android.\"\n  else\n    echo \"ERROR: el navegador no lleg\u00f3 a bajarse (la descarga se cort\u00f3 a mitad).\"\n    echo \"Vuelve a intentarlo: lo bajado se reanuda. Si se repite, avisa desde Ajustes \u2192 Contar un problema.\"\n  fi\n  exit 1\nfi'''
        new_block = r'''# comprobar espacio libre (zip ~200 MB + desempaquetado ~420 MB)
LIBRE_KB=$(df -Pk /opt/hefesto 2>/dev/null | tail -n 1 | { read _fs _b _u avail _r; echo $avail; })
[ -n \"$LIBRE_KB\" ] || LIBRE_KB=$(df -Pk / 2>/dev/null | tail -n 1 | { read _fs _b _u avail _r; echo $avail; })
if [ -n \"$LIBRE_KB\" ] && [ \"$LIBRE_KB\" -lt 700000 ]; then
  echo \"ERROR: queda poco espacio libre (~$((LIBRE_KB/1024)) MB). Chromium necesita ~700 MB libres (descarga + desempaquetado). Libera espacio y vuelve a intentarlo.\"
  exit 1
fi
manual_install_chromium() {
  PWCORE=/usr/local/lib/node_modules/playwright-core
  REV=$(node -e \"try{const b=require('$PWCORE/browsers.json');const c=b.browsers.find(x=>x.name==='chromium');process.stdout.write(String(c.revision||''));}catch(e){}\" 2>/dev/null || true)
  VER=$(node -e \"try{const b=require('$PWCORE/browsers.json');const c=b.browsers.find(x=>x.name==='chromium');process.stdout.write(String(c.browserVersion||''));}catch(e){}\" 2>/dev/null || true)
  [ -n \"$REV\" ] || { echo \"No pude leer la revision de Chromium desde playwright-core.\"; return 1; }
  if [ -n \"$VER\" ]; then
    URL=\"https://cdn.playwright.dev/builds/cft/${VER}/linux-arm64/chrome-linux-arm64.zip\"
  else
    URL=\"https://cdn.playwright.dev/builds/chromium/${REV}/chromium-linux-arm64.zip\"
  fi
  DEST=\"/opt/hefesto/navegador/chromium-${REV}\"
  TMP=\"/tmp/hefesto-chromium.zip\"
  rm -rf \"$DEST\" \"$TMP\" 2>/dev/null || true
  mkdir -p /opt/hefesto/navegador
  echo \"Descargando Chromium manualmente: $URL\"
  curl -L --retry 4 --retry-delay 2 -C - -o \"$TMP\" \"$URL\" >> /tmp/hefesto-chromium.log 2>&1 || { echo \"curl fallo al bajar Chromium\"; return 1; }
  echo \"Desempaquetando Chromium...\"
  RC=1
  if command -v unzip >/dev/null 2>&1; then
    unzip -q -o \"$TMP\" -d \"$DEST\" >> /tmp/hefesto-chromium.log 2>&1 && RC=0 || RC=$?
  fi
  if [ \"$RC\" != \"0\" ] && command -v python3 >/dev/null 2>&1; then
    DEST=\"$DEST\" python3 - <<'PY' >> /tmp/hefesto-chromium.log 2>&1
import zipfile, os
z=zipfile.ZipFile('/tmp/hefesto-chromium.zip')
dest=os.environ['DEST']
os.makedirs(dest, exist_ok=True)
z.extractall(dest)
z.close()
print('ok')
PY
    RC=$?
  fi
  rm -f \"$TMP\" 2>/dev/null || true
  [ $RC -eq 0 ] || { echo \"No se pudo desempaquetar Chromium (falta unzip/python3 o el zip está dañado).\"; return 1; }
  find \"$DEST\" -type f \\( -name chrome -o -name headless_shell -o -name chrome-headless-shell -o -name chrome_crashpad_handler \\) -exec chmod 755 {} + 2>/dev/null || true
  touch \"$DEST/INSTALLATION_COMPLETE\" 2>/dev/null || true
  find \"$DEST\" -type f -name chrome -print -quit 2>/dev/null | grep -q . && return 0
  find \"$DEST\" -type f -name headless_shell -print -quit 2>/dev/null | grep -q . && return 0
  echo \"No encontré el binario de Chrome tras desempaquetar.\"
  return 1
}
instalar_chromium() {
  NAVEGADOR_CODIGO=0
  MALLOC_ARENA_MAX=2 NODE_OPTIONS=\"${NODE_OPTIONS:-} --max-old-space-size=384\" PLAYWRIGHT_BROWSERS_PATH=/opt/hefesto/navegador playwright-core install chromium > /tmp/hefesto-chromium.log 2>&1 || NAVEGADOR_CODIGO=$?
  tail -3 /tmp/hefesto-chromium.log || true
  if [ \"$NAVEGADOR_CODIGO\" != \"0\" ]; then
    echo \"Instalador de Playwright falló (código $NAVEGADOR_CODIGO), intento descarga manual...\"
    manual_install_chromium && return 0
    return $NAVEGADOR_CODIGO
  fi
  return 0
}
instalar_chromium || true
HAY_NAVEGADOR=no
if find /opt/hefesto/navegador -type f -name chrome -print -quit 2>/dev/null | grep -q .; then HAY_NAVEGADOR=si; fi
if find /opt/hefesto/navegador -type f -name headless_shell -print -quit 2>/dev/null | grep -q .; then HAY_NAVEGADOR=si; fi
if [ \"$HAY_NAVEGADOR\" != \"si\" ]; then
  echo \"Primer intento fall\u00f3; limpio descarga parcial y reintento una vez...\"
  rm -rf /opt/hefesto/navegador/chromium-* /opt/hefesto/navegador/.links/* 2>/dev/null || true
  instalar_chromium || true
  HAY_NAVEGADOR=no
  if find /opt/hefesto/navegador -type f -name chrome -print -quit 2>/dev/null | grep -q .; then HAY_NAVEGADOR=si; fi
  if find /opt/hefesto/navegador -type f -name headless_shell -print -quit 2>/dev/null | grep -q .; then HAY_NAVEGADOR=si; fi
fi
if [ \"$HAY_NAVEGADOR\" != \"si\" ]; then
  echo \"ERROR: no se pudo instalar Chromium (el instalador fall\u00f3, c\u00f3digo $NAVEGADOR_CODIGO).\"
  echo \"Lo \u00faltimo que dijo:\"
  tail -8 /tmp/hefesto-chromium.log 2>/dev/null || true
  LIBRE_MB=$(df -Pm /opt/hefesto 2>/dev/null | tail -n 1 | { read _fs _b _u avail _r; echo $avail; })
  [ -n \"$LIBRE_MB\" ] || LIBRE_MB=$(df -Pm / 2>/dev/null | tail -n 1 | { read _fs _b _u avail _r; echo $avail; })
  [ -n \"$LIBRE_MB\" ] && echo \"Espacio libre ahora: ${LIBRE_MB} MB.\"
  echo \"Suele ser falta de espacio (necesita ~700 MB libres) o un fallo del instalador de Node/proot en este Android (crash tipo 'double free' / c\u00f3digo 134). Libera espacio y vuelve a intentarlo; si se repite, avisa desde Ajustes \u2192 Contar un problema.\"
  exit 1
fi'''.replace('\n', '\\n')
        if new_block in new:
            print('already applied')
        elif old_block in new:
            new = new.replace(old_block, new_block)
            print('replaced')
        else:
            print('NOT FOUND')

    if new != text:
        path.write_text(new)
        count += 1

NEW_SHELVES = [
    ('red', 'Сеть', 'Порты, DNS, маршруты, HTTP и gRPC в терминале'),
    ('database', 'Базы данных', 'SQL-базы, консольные клиенты и аналитические запросы к файлам'),
    ('seguridad', 'Безопасность', 'Шифрование, секреты, подписи и анализ уязвимостей'),
    ('documentacion', 'Документация', 'Генерация документации, диаграмм и книг из текста'),
    ('devops', 'DevOps/Инфраструктура', 'Кластеры, инфраструктура как код, секреты и нагрузочные тесты'),
    ('interfaz', 'Интерфейс и дизайн', 'Оптимизация изображений, SVG, шрифтов и стилей для веба'),
    ('motores', 'Движки и игры', 'Игровые движки и выделенные серверы для 3D-проектов'),
    ('pruebas', 'Тестирование', 'Тесты, линтеры и форматирование для Bash, Docker, Markdown и YAML'),
]


def smali_string(value):
    out = []
    for ch in value:
        code = ord(ch)
        if ch == '"':
            out.append('\\"')
        elif ch == '\\':
            out.append('\\\\')
        elif 32 <= code < 127:
            out.append(ch)
        elif code <= 0xFFFF:
            out.append(f'\\u{code:04x}')
        else:
            code -= 0x10000
            out.append(f'\\u{0xD800 + (code >> 10):04x}')
            out.append(f'\\u{0xDC00 + (code & 0x3FF):04x}')
    return ''.join(out)


def patch_once(path, old, new, label):
    if not path.exists():
        return
    t = path.read_text()
    if new in t:
        print(f'{label}: already applied')
    elif old in t:
        path.write_text(t.replace(old, new, 1))
        print(f'{label}: applied')
    else:
        print(f'{label}: NOT FOUND')


def patch_after(path, anchor, old, new, label, window=8000):
    if not path.exists():
        return
    t = path.read_text()
    i = t.find(anchor)
    if i < 0:
        print(f'{label}: NOT FOUND')
        return
    j = t.find(old, i, i + window)
    if j >= 0:
        path.write_text(t[:j] + new + t[j + len(old):])
        print(f'{label}: applied')
    elif t.find(new, i, i + window) >= 0:
        print(f'{label}: already applied')
    else:
        print(f'{label}: NOT FOUND')


def insert_after(path, anchor, insertion, label):
    if not path.exists():
        return
    t = path.read_text()
    if insertion in t:
        print(f'{label}: already applied')
        return
    i = t.find(anchor)
    if i < 0:
        print(f'{label}: NOT FOUND')
        return
    path.write_text(t[:i + len(anchor)] + insertion + t[i + len(anchor):])
    print(f'{label}: applied')


def shelf_equals_chain(prefix, pairs):
    lines = []
    for gid, value in pairs:
        label = f':forge_{prefix}_{gid}'
        lines.extend([
            f'    const-string v0, "{smali_string(gid)}"',
            '',
            '    invoke-virtual {p0, v0}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z',
            '',
            '    move-result v0',
            '',
            f'    if-eqz v0, {label}',
            '',
            f'    const-string p0, "{smali_string(value)}"',
            '',
            '    goto :goto_1',
            '',
            label,
            '',
        ])
    return '\n'.join(lines)


p_smali = ROOT / 'smali/W1/P.smali'
patch_once(
    p_smali,
    '    const-string v9, "media"\n\n'
    '    const-string v12, "data"\n\n'
    '    move-object/from16 v45, v4\n\n'
    '    const-string v4, "dev"\n\n'
    '    move-object/from16 v46, v3\n\n'
    '    const-string v3, "android"\n\n'
    '    filled-new-array {v4, v3, v10, v9, v12}, [Ljava/lang/String;\n\n'
    '    move-result-object v3\n\n'
    '    invoke-static {v3}, Ld2/m;->k2([Ljava/lang/Object;)Ljava/util/Set;\n\n'
    '    move-result-object v3\n\n'
    '    invoke-interface {v3, v5}, Ljava/util/Set;->contains(Ljava/lang/Object;)Z\n\n'
    '    move-result v3',
    '    move-object/from16 v45, v4\n\n'
    '    const-string v4, "dev"\n\n'
    '    move-object/from16 v46, v3\n\n'
    '    sget-object v3, LW1/k1;->b:Ljava/util/List;\n\n'
    '    invoke-interface {v3, v5}, Ljava/util/List;->contains(Ljava/lang/Object;)Z\n\n'
    '    move-result v3',
    'agora group whitelist',
)

k_smali = ROOT / 'smali/W1/k1.smali'
patch_once(
    k_smali,
    '    const-string v0, "android"\n\n'
    '    const-string v1, "terminal"\n\n'
    '    const-string v2, "dev"\n\n'
    '    const-string v3, "media"\n\n'
    '    const-string v4, "data"\n\n'
    '    filled-new-array {v2, v0, v1, v3, v4}, [Ljava/lang/String;\n\n'
    '    move-result-object v0',
    '    const-string v0, "dev"\n\n'
    '    const-string v1, "android"\n\n'
    '    const-string v2, "terminal"\n\n'
    '    const-string v3, "media"\n\n'
    '    const-string v4, "data"\n\n'
    '    const-string v5, "red"\n\n'
    '    const-string v6, "database"\n\n'
    '    const-string v7, "seguridad"\n\n'
    '    const-string v8, "documentacion"\n\n'
    '    const-string v9, "devops"\n\n'
    '    const-string v10, "interfaz"\n\n'
    '    const-string v11, "motores"\n\n'
    '    const-string v12, "pruebas"\n\n'
    '    filled-new-array/range {v0 .. v12}, [Ljava/lang/String;\n\n'
    '    move-result-object v0',
    'agora shelf list',
)

for anchor, group_const, label in (
    ('const-string v82, "toolchain:godot"', 'const-string v87, "dev"', 'agora Godot group'),
    ('const-string v83, "toolchain:godot.web"', 'const-string v88, "dev"', 'agora Godot web group'),
    ('const-string v84, "toolchain:godot.linux"', 'const-string v89, "dev"', 'agora Godot linux group'),
    ('const-string v85, "toolchain:godot.windows"', 'const-string v90, "dev"', 'agora Godot windows group'),
):
    patch_after(k_smali, anchor, group_const, group_const.replace('"dev"', '"motores"'), label)

j_anchor = (
    '.method public static j(Ljava/lang/String;)Ljava/lang/String;\n'
    '    .locals 1\n\n'
    '    const-string v0, "group"\n\n'
    '    invoke-static {p0, v0}, Lr2/i;->e(Ljava/lang/Object;Ljava/lang/String;)V\n'
)
k_anchor = j_anchor.replace('public static j(', 'public static k(')
insert_after(
    k_smali,
    j_anchor,
    '\n' + shelf_equals_chain('j', [(gid, subtitle) for gid, _, subtitle in NEW_SHELVES]),
    'agora shelf subtitles',
)
insert_after(
    k_smali,
    k_anchor,
    '\n' + shelf_equals_chain('k', [(gid, title) for gid, title, _ in NEW_SHELVES]),
    'agora shelf titles',
)

q_smali = ROOT / 'smali/Z1/q2.smali'
COLOR_GROUPS = [
    ('red', '8', '0xffe05252L', '0x1b891'),
    ('database', '9', '0xff42a5f5L', '0x6aa9117b'),
    ('seguridad', '10', '0xff66bb6aL', '-0x52aae0d0'),
    ('documentacion', '11', '0xff26c6daL', '0x5e96286b'),
    ('devops', '12', '0xff7e57c2L', '-0x4f94c983'),
    ('interfaz', '13', '0xffec407aL', '0x21ffa8c3'),
    ('motores', '14', '0xffffa726L', '0x4a07fbe3'),
    ('pruebas', '15', '0xff9ccc65L', '-0x121d793e'),
]
if q_smali.exists():
    color_blocks = '\n'.join(
        f'''    :sswitch_{label}
    move-object/from16 v46, v2
    const-string v47, "{gid}"
    invoke-virtual/range {{v46 .. v47}}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v5

    if-nez v5, :goto_7

    const-wide v18, {color}

    invoke-static/range {{v18 .. v19}}, Lh0/M;->d(J)J

    move-result-wide v18

    goto :goto_6
'''
        for gid, label, color, _ in COLOR_GROUPS
    )
    patch_once(
        q_smali,
        '    goto :goto_6\n\n    :goto_8\n    sget-object v5, LW1/k1;->a:LW1/k1;',
        '    goto :goto_6\n\n' + color_blocks + '    :goto_8\n    sget-object v5, LW1/k1;->a:LW1/k1;',
        'agora shelf color cases',
    )
    sparse_old = (
        '    :sswitch_data_0\n'
        '    .sparse-switch\n'
        '        -0x46686d84 -> :sswitch_3\n'
        '        -0x3357c991 -> :sswitch_2\n'
        '        0x2eefaa -> :sswitch_1\n'
        '        0x62f6fe4 -> :sswitch_0\n'
    )
    sparse_new = sparse_old + ''.join(f'        {hash_} -> :sswitch_{label}\n' for _, label, _, hash_ in COLOR_GROUPS)
    patch_once(q_smali, sparse_old, sparse_new, 'agora shelf color switch')
    patch_once(
        q_smali,
        '    const-string v1, "La tienda de herramientas de Forge."',
        '    const-string v1, "Магазин инструментов Forge."',
        'agora Russian store launcher',
    )

patch_once(
    k_smali,
    '    const-string v40, "hefesto_paquetes python3 python3-pip python3-venv"',
    '    const-string v40, "set -e\\n'
    'python3 --version\\n'
    'if ! python3 -m pip --version >/dev/null 2>&1; then\\n'
    '  python3 -m ensurepip --user --upgrade >/tmp/forge-pip-install.log 2>&1 || true\\n'
    'fi\\n'
    'if ! python3 -m pip --version >/dev/null 2>&1; then\\n'
    '  D=/var/cache/hefesto/descargas\\n'
    '  mkdir -p \\"$D\\"\\n'
    '  curl -fsSL -o \\"$D/get-pip.py\\" https://bootstrap.pypa.io/get-pip.py\\n'
    '  python3 \\"$D/get-pip.py\\" --user --break-system-packages >>/tmp/forge-pip-install.log 2>&1 || python3 \\"$D/get-pip.py\\" --user >>/tmp/forge-pip-install.log 2>&1\\n'
    '  rm -f \\"$D/get-pip.py\\"\\n'
    'fi\\n'
    'export PATH=\\"$HOME/.local/bin:$PATH\\"\\n'
    'for c in pip pip3; do\\n'
    '  [ -x \\"$HOME/.local/bin/$c\\" ] && ln -sf \\"$HOME/.local/bin/$c\\" \\"/usr/local/bin/$c\\"\\n'
    'done\\n'
    'python3 -m pip --version\\n'
    'command -v pip3 >/dev/null 2>&1 || { echo \\"Не удалось установить pip3\\"; exit 1; }"',
    'agora Python installer',
)
patch_once(
    k_smali,
    '    const-string v45, "Int\\u00e9rprete de Python con pip y entornos virtuales (venv). Sirve para scripts, automatizar tareas, webs con Django o Flask y an\\u00e1lisis de datos. Trae compilador de C porque algunas librer\\u00edas lo usan al instalarse. Ejemplo: \\u00abpython3 -m venv .venv\\u00bb."',
    '    const-string v45, "Интерпретатор Python с pip и виртуальными окружениями (venv). Для скриптов, автоматизации, веб-приложений Django/Flask и анализа данных. Пример: «python3 -m venv .venv»."',
    'agora Python description',
)
patch_once(
    k_smali,
    '    const-string v46, "hefesto_quitar python3-pip python3-venv\\nrm -rf /root/.cache/pip"',
    "    const-string v46, \"echo 'Python Forge: pip входит в компонент Python и не удаляется из системы.'\"",
    'agora Python remover',
)
patch_once(
    k_smali,
    '    const-string v52, "hefesto_paquetes openjdk-21-jdk-headless maven && mvn -v | head -1"',
    '    const-string v52, "set -e\\n'
    'hefesto_paquetes openjdk-21-jdk-headless\\n'
    'if ! command -v mvn >/dev/null 2>&1; then\\n'
    '  rm -rf /opt/forge/maven /tmp/forge-maven.tar.gz\\n'
    '  mkdir -p /opt/forge/maven\\n'
    '  curl -fsSL -o /tmp/forge-maven.tar.gz https://archive.apache.org/dist/maven/maven-3/3.9.9/binaries/apache-maven-3.9.9-bin.tar.gz\\n'
    '  tar -xzf /tmp/forge-maven.tar.gz -C /opt/forge/maven --strip-components=1\\n'
    '  ln -sf /opt/forge/maven/bin/mvn /usr/local/bin/mvn\\n'
    '  rm -f /tmp/forge-maven.tar.gz\\n'
    'fi\\n'
    'mvn -v | head -1"',
    'agora Maven installer',
)
patch_once(
    k_smali,
    '    const-string v58, "hefesto_quitar openjdk-21-jdk-headless maven"',
    '    const-string v58, "hefesto_quitar openjdk-21-jdk-headless\\nrm -f /usr/local/bin/mvn\\nrm -rf /opt/forge/maven"',
    'agora Maven remover',
)

j0_smali = ROOT / 'smali/W1/j0.smali'
patch_once(
    j0_smali,
    '    const-string p2, "echo \\"$(id -u postgres 2>/dev/null):$(id -g postgres 2>/dev/null)\\""',
    '    const-string p2, "id -u postgres >/dev/null 2>&1 || (adduser --system --group --home /var/lib/postgresql --no-create-home postgres >/dev/null 2>&1 || useradd --system -U -d /var/lib/postgresql postgres >/dev/null 2>&1) || true; echo \\"$(id -u postgres 2>/dev/null):$(id -g postgres 2>/dev/null)\\""',
    'postgres user bootstrap',
)

c_smali = ROOT / 'smali/Y1/c.smali'

patch_once(
    c_smali,
    '    const-string v2, "python3 python3-pip"',
    '    const-string v2, "python3"',
    'agora python package map',
)
patch_once(
    c_smali,
    '    const-string v4, "python3-pip"',
    '    const-string v4, "python3"',
    'agora pip package map',
)

b_smali = ROOT / 'smali/T1/b.smali'
patch_once(
    b_smali,
    '    sput-object v3, LT1/b;->d:LO/g0;\n\n'
    '    invoke-static {v1, v0}, LO/d;->O(Ljava/lang/Object;LO/I0;)LO/g0;\n\n'
    '    move-result-object v1\n\n'
    '    sput-object v1, LT1/b;->e:LO/g0;',
    '    sput-object v3, LT1/b;->d:LO/g0;\n\n'
    '    const-string v1, "ru"\n\n'
    '    invoke-static {v1, v0}, LO/d;->O(Ljava/lang/Object;LO/I0;)LO/g0;\n\n'
    '    move-result-object v1\n\n'
    '    sput-object v1, LT1/b;->e:LO/g0;',
    'agora Russian default locale',
)

k_lang = ROOT / 'smali/Q1/k.smali'
patch_once(
    k_lang,
    '    move-object/from16 v16, v14',
    '    const-string v16, "ru"',
    'agora supported locales',
)
patch_once(
    k_lang,
    '    filled-new-array/range {v0 .. v13}, [LQ1/j;',
    '    filled-new-array/range {v1 .. v13}, [LQ1/j;',
    'agora remove Spanish locale option',
)

i_smali = ROOT / 'smali/Q1/i.smali'
patch_once(
    i_smali,
    '    :cond_1\n    const-string v0, "en"\n\n    :goto_0\n    return-object v0\n.end method',
    '    :cond_1\n    const-string v0, "ru"\n\n    :goto_0\n    return-object v0\n.end method',
    'agora Russian locale fallback',
)

default_theme = {
    'formato': 1,
    'nombre': 'Black and Green',
    'apariencia': {
        'theme': 'dark',
        'dynamicColor': False,
        'accent': 'naranja',
        'accentModo': 'personalizado',
        'accentCustom': -16711936,
        'lienzo': 'personalizado',
        'lienzoCustom': -14277339,
        'radius': 'normal',
        'gradientBackground': False,
        'gradientIntensity': 'notable',
        'amoled': True,
        'uiDensity': 'compacta',
        'chatFuente': 'app',
        'chatTamano': 'normal',
        'chatFondo': 'liso',
        'lineSpacing': 'normal',
        'letterSpacing': 'normal',
    },
    'estilo': {
        'fuenteCuerpo': 'sistema',
        'fuenteTitulos': 'marca',
        'burbujaForma': 'redonda',
        'burbujaOpacidad': 'velo',
        'burbujaColor': 'acento',
        'barras': 'invisible',
        'forjando': 'fragua',
    },
}
p0_smali = ROOT / 'smali/T1/P0.smali'
if p0_smali.exists():
    theme_json = json.dumps(default_theme, ensure_ascii=True, separators=(',', ':'))
    theme_literal = theme_json.replace('\\', '\\\\').replace('"', '\\"')
    t = p0_smali.read_text()
    old = '''    const-string v3, "aparienciaGuardada"

    const-string v4, ""

    invoke-interface {v0, v3, v4}, Landroid/content/SharedPreferences;->getString(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;

    move-result-object v0

    if-nez v0, :cond_0'''
    new = old.replace('const-string v4, ""', f'const-string v4, "{theme_literal}"', 1)
    if old in t:
        p0_smali.write_text(t.replace(old, new, 1))
        print('forge default theme: applied')
    elif f'const-string v4, "{theme_literal}"' in t:
        print('forge default theme: already applied')
    else:
        print('forge default theme: startup block not found')

k1_smali = ROOT / 'smali/U1/K1.smali'
patch_once(
    k1_smali,
    '.field public final e:Ljava/util/Set;\n\n\n# direct methods',
    '.field public final e:Ljava/util/Set;\n\n.field public satsuma:Z\n\n\n# direct methods',
    'satsumaestro K1 field',
)
patch_once(
    k1_smali,
    '.method public static A()Ljava/lang/String;',
    '.method public constructor <init>(LW1/v0;LA0/T0;Z)V\n'
    '    .locals 0\n\n'
    '    invoke-direct {p0, p1, p2}, LU1/K1;-><init>(LW1/v0;LA0/T0;)V\n\n'
    '    iput-boolean p3, p0, LU1/K1;->satsuma:Z\n\n'
    '    return-void\n'
    '.end method\n\n'
    '.method public static A()Ljava/lang/String;',
    'satsumaestro K1 constructor',
)
patch_once(
    k1_smali,
    '.method public final a()Ljava/lang/String;\n'
    '    .locals 1\n\n'
    '    const-string v0, "opencode"\n\n'
    '    return-object v0\n'
    '.end method',
    '.method public final a()Ljava/lang/String;\n'
    '    .locals 1\n\n'
    '    iget-boolean v0, p0, LU1/K1;->satsuma:Z\n\n'
    '    if-nez v0, :cond_forge_oc_id\n\n'
    '    const-string v0, "satsumaestro"\n\n'
    '    return-object v0\n\n'
    '    :cond_forge_oc_id\n'
    '    const-string v0, "opencode"\n\n'
    '    return-object v0\n'
    '.end method',
    'satsumaestro K1 id',
)
patch_once(
    k1_smali,
    '.method public final b()Ljava/lang/String;\n'
    '    .locals 1\n\n'
    '    const-string v0, "OpenCode"\n\n'
    '    return-object v0\n'
    '.end method',
    '.method public final b()Ljava/lang/String;\n'
    '    .locals 1\n\n'
    '    iget-boolean v0, p0, LU1/K1;->satsuma:Z\n\n'
    '    if-nez v0, :cond_forge_oc_name\n\n'
    '    const-string v0, "Satsumaestro"\n\n'
    '    return-object v0\n\n'
    '    :cond_forge_oc_name\n'
    '    const-string v0, "OpenCode"\n\n'
    '    return-object v0\n'
    '.end method',
    'satsumaestro K1 name',
)
patch_once(
    k1_smali,
    '.method public final f()Ljava/lang/String;\n'
    '    .locals 1\n\n'
    '    const-string v0, "Agente de c\\u00f3digo abierto.',
    '.method public final f()Ljava/lang/String;\n'
    '    .locals 1\n\n'
    '    iget-boolean v0, p0, LU1/K1;->satsuma:Z\n\n'
    '    if-nez v0, :cond_forge_oc_desc\n\n'
    '    const-string v0, "Agente CLI para modelos locales (Ollama, LM Studio, llama.cpp) y APIs en la nube, con Apache 2.0."\n\n'
    '    invoke-static {v0}, LQ1/i;->B(Ljava/lang/String;)Ljava/lang/String;\n\n'
    '    move-result-object v0\n\n'
    '    return-object v0\n\n'
    '    :cond_forge_oc_desc\n'
    '    const-string v0, "Agente de c\\u00f3digo abierto.',
    'satsumaestro K1 description',
)
patch_once(
    k1_smali,
    '.method public final h()Ljava/lang/String;\n'
    '    .locals 1\n\n'
    '    const-string v0, "Gratis (clave aparte)"',
    '.method public final h()Ljava/lang/String;\n'
    '    .locals 1\n\n'
    '    iget-boolean v0, p0, LU1/K1;->satsuma:Z\n\n'
    '    if-nez v0, :cond_forge_oc_license\n\n'
    '    const-string v0, "Apache 2.0"\n\n'
    '    invoke-static {v0}, LQ1/i;->B(Ljava/lang/String;)Ljava/lang/String;\n\n'
    '    move-result-object v0\n\n'
    '    return-object v0\n\n'
    '    :cond_forge_oc_license\n'
    '    const-string v0, "Gratis (clave aparte)"',
    'satsumaestro K1 license',
)
patch_once(
    k1_smali,
    '.method public final i()Ljava/lang/String;\n'
    '    .locals 1\n\n'
    '    const-string v0, "El programa es gratis',
    '.method public final i()Ljava/lang/String;\n'
    '    .locals 1\n\n'
    '    iget-boolean v0, p0, LU1/K1;->satsuma:Z\n\n'
    '    if-nez v0, :cond_forge_oc_help\n\n'
    '    const-string v0, "Instala SATSUMAESTRO desde Agora (toolchain:satsumaestro). En «Acceso» elige un proveedor de API en la nube y pega tu clave; en «Modelo predeterminado» elige el modelo y pulsa «Probar». Sin terminal ni Ollama."\n\n'
    '    invoke-static {v0}, LQ1/i;->B(Ljava/lang/String;)Ljava/lang/String;\n\n'
    '    move-result-object v0\n\n'
    '    return-object v0\n\n'
    '    :cond_forge_oc_help\n'
    '    const-string v0, "El programa es gratis',
    'satsumaestro K1 help',
)
patch_once(
    k1_smali,
    '.method public final k()Z\n'
    '    .locals 2\n\n'
    '    iget-object v0, p0, LU1/K1;->a:LW1/v0;',
    '.method public final k()Z\n'
    '    .locals 2\n\n'
    '    iget-boolean v0, p0, LU1/K1;->satsuma:Z\n\n'
    '    if-nez v0, :cond_forge_oc_check\n\n'
    '    const-string v0, "/usr/local/bin/stro-forge"\n\n'
    '    iget-object v1, p0, LU1/K1;->a:LW1/v0;\n\n'
    '    invoke-virtual {v1, v0}, LW1/v0;->o(Ljava/lang/String;)Ljava/io/File;\n\n'
    '    move-result-object v0\n\n'
    '    invoke-virtual {v0}, Ljava/io/File;->exists()Z\n\n'
    '    move-result v0\n\n'
    '    return v0\n\n'
    '    :cond_forge_oc_check\n'
    '    iget-object v0, p0, LU1/K1;->a:LW1/v0;',
    'satsumaestro K1 availability',
)
patch_once(
    k1_smali,
    '    new-instance v0, Ljava/io/File;\n\n'
    '    iget-object v3, v1, LU1/K1;->a:LW1/v0;\n\n'
    '    const-string v6, "root/.cache/opencode"\n\n'
    '    invoke-virtual {v3, v6}, LW1/v0;->o(Ljava/lang/String;)Ljava/io/File;',
    '    new-instance v0, Ljava/io/File;\n\n'
    '    iget-object v3, v1, LU1/K1;->a:LW1/v0;\n\n'
    '    const-string v6, "root/.cache/opencode"\n\n'
    '    iget-boolean v4, v1, LU1/K1;->satsuma:Z\n\n'
    '    if-nez v4, :cond_forge_oc_cache\n\n'
    '    const-string v6, "root/.cache/satsumaestro"\n\n'
    '    :cond_forge_oc_cache\n\n'
    '    invoke-virtual {v3, v6}, LW1/v0;->o(Ljava/lang/String;)Ljava/io/File;',
    'satsumaestro K1 model cache',
)

p7_smali = ROOT / 'smali/Z1/p7.smali'
patch_once(
    p7_smali,
    '.field public final j:LU1/K1;\n',
    '.field public final j:LU1/K1;\n\n.field public final st:LU1/K1;\n',
    'satsumaestro p7 field',
)
patch_once(
    p7_smali,
    '    invoke-direct {v0, v8, v12}, LU1/K1;-><init>(LW1/v0;LA0/T0;)V\n\n'
    '    iput-object v0, v1, LZ1/p7;->j:LU1/K1;\n',
    '    invoke-direct {v0, v8, v12}, LU1/K1;-><init>(LW1/v0;LA0/T0;)V\n\n'
    '    iput-object v0, v1, LZ1/p7;->j:LU1/K1;\n\n'
    '    new-instance v0, LU1/K1;\n\n'
    '    iget-object v8, v1, LZ1/p7;->e:LW1/v0;\n\n'
    '    const/4 v9, 0x1\n\n'
    '    invoke-direct {v0, v8, v12, v9}, LU1/K1;-><init>(LW1/v0;LA0/T0;Z)V\n\n'
    '    iput-object v0, v1, LZ1/p7;->st:LU1/K1;\n',
    'satsumaestro p7 instance',
)
patch_once(
    p7_smali,
    '    const/4 v11, 0x4\n\n'
    '    new-array v11, v11, [LU1/i0;\n\n'
    '    aput-object v0, v11, v4\n\n'
    '    aput-object v8, v11, v7\n\n'
    '    aput-object v9, v11, v5\n\n'
    '    aput-object v10, v11, v3\n',
    '    const/4 v11, 0x5\n\n'
    '    new-array v11, v11, [LU1/i0;\n\n'
    '    aput-object v0, v11, v4\n\n'
    '    aput-object v8, v11, v7\n\n'
    '    aput-object v9, v11, v5\n\n'
    '    aput-object v10, v11, v3\n\n'
    '    const/4 v8, 0x4\n\n'
    '    iget-object v0, v1, LZ1/p7;->st:LU1/K1;\n\n'
    '    aput-object v0, v11, v8\n',
    'satsumaestro p7 agent list',
)

j0_smali = ROOT / 'smali/U1/j0.smali'
patch_once(
    j0_smali,
    '.method static constructor <clinit>()V\n'
    '    .locals 5\n\n'
    '    const-string v0, "droidagent"\n\n'
    '    const-string v1, "antigravity"\n\n'
    '    const-string v2, "opencode"\n\n'
    '    const-string v3, "hefesto-local"\n\n'
    '    filled-new-array {v0, v1, v2, v3}, [Ljava/lang/String;',
    '.method static constructor <clinit>()V\n'
    '    .locals 6\n\n'
    '    const-string v0, "droidagent"\n\n'
    '    const-string v1, "antigravity"\n\n'
    '    const-string v2, "opencode"\n\n'
    '    const-string v3, "hefesto-local"\n\n'
    '    const-string v4, "satsumaestro"\n\n'
    '    filled-new-array {v0, v1, v2, v3, v4}, [Ljava/lang/String;',
    'satsumaestro j0 allowed ids',
)

jb_smali = ROOT / 'smali/Z1/Jb.smali'
patch_once(
    jb_smali,
    '    :cond_0\n'
    '    const-string v0, "opencode"\n\n'
    '    invoke-static {p0, v0}, Lr2/i;->a(Ljava/lang/Object;Ljava/lang/Object;)Z\n\n'
    '    move-result p0',
    '    :cond_0\n'
    '    const-string v0, "satsumaestro"\n\n'
    '    invoke-static {p0, v0}, Lr2/i;->a(Ljava/lang/Object;Ljava/lang/Object;)Z\n\n'
    '    move-result v0\n\n'
    '    if-nez v0, :cond_forge_opencode\n\n'
    '    const-string p0, "Satsumaestro"\n\n'
    '    goto :goto_0\n\n'
    '    :cond_forge_opencode\n'
    '    const-string v0, "opencode"\n\n'
    '    invoke-static {p0, v0}, Lr2/i;->a(Ljava/lang/Object;Ljava/lang/Object;)Z\n\n'
    '    move-result p0',
    'satsumaestro Jb label',
)

l1_smali = ROOT / 'smali/U1/l1.smali'
patch_once(
    l1_smali,
    '    sget-object v24, LU1/K1;->f:Ljava/util/List;\n\n'
    '    const-string v24, "/root/.opencode/bin/opencode"\n',
    '    sget-object v24, LU1/K1;->f:Ljava/util/List;\n\n'
    '    const-string v24, "/root/.opencode/bin/opencode"\n\n'
    '    iget-boolean v0, v7, LU1/K1;->satsuma:Z\n\n'
    '    if-nez v0, :cond_forge_satsuma_bin\n\n'
    '    const-string v24, "/usr/local/bin/stro-forge"\n\n'
    '    :cond_forge_satsuma_bin\n',
    'satsumaestro l1 binary',
)

patch_once(
    p7_smali,
    '    :goto_2\n'
    '    return-void\n\n'
    '    nop\n\n'
    '    :sswitch_data_0\n'
    '    .sparse-switch\n'
    '        -0x4a7a6dcb -> :sswitch_5\n',
    '    :sswitch_6\n'
    '    const-string v0, "satsumaestro"\n\n'
    '    invoke-virtual {p1, v0}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z\n\n'
    '    move-result p1\n\n'
    '    if-nez p1, :cond_3\n\n'
    '    iget-object p1, p0, LZ1/p7;->st:LU1/K1;\n\n'
    '    iget-object p1, p1, LU1/K1;->b:LA0/T0;\n\n'
    '    const-string v0, "oc_model"\n\n'
    '    invoke-virtual {p1, v0, p2}, LA0/T0;->D(Ljava/lang/String;Ljava/lang/String;)V\n\n'
    '    goto/16 :goto_1\n\n'
    '    :goto_2\n'
    '    return-void\n\n'
    '    nop\n\n'
    '    :sswitch_data_0\n'
    '    .sparse-switch\n'
    '        -0x2949bc99 -> :sswitch_6\n'
    '        -0x4a7a6dcb -> :sswitch_5\n',
    'satsumaestro p7 j0 model',
)

e_smali = ROOT / 'smali/Z1/E.smali'
patch_once(
    e_smali,
    '    :sswitch_3\n'
    '    const/4 v3, 0x0\n\n'
    '    const-string v4, "opencode"\n\n'
    '    invoke-virtual {v2, v4}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z\n\n'
    '    move-result v2\n\n'
    '    if-nez v2, :cond_41\n\n'
    '    goto :goto_27\n\n'
    '    :cond_41\n'
    '    const v2, -0x5e03f484\n\n'
    '    invoke-virtual {v0, v2}, LO/p;->V(I)V\n\n'
    '    invoke-static {v3, v0, v1}, LZ1/Cf;->w(ILO/p;LZ1/p7;)V\n\n'
    '    invoke-virtual {v0, v3}, LO/p;->p(Z)V\n\n'
    '    goto :goto_28\n',
    '    :sswitch_3\n'
    '    const/4 v3, 0x0\n\n'
    '    const-string v4, "opencode"\n\n'
    '    invoke-virtual {v2, v4}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z\n\n'
    '    move-result v2\n\n'
    '    if-nez v2, :cond_41\n\n'
    '    goto :goto_27\n\n'
    '    :cond_41\n'
    '    const v2, -0x5e03f484\n\n'
    '    invoke-virtual {v0, v2}, LO/p;->V(I)V\n\n'
    '    invoke-static {v3, v0, v1}, LZ1/Cf;->w(ILO/p;LZ1/p7;)V\n\n'
    '    invoke-virtual {v0, v3}, LO/p;->p(Z)V\n\n'
    '    goto :goto_28\n\n'
    '    :sswitch_7\n'
    '    const/4 v3, 0x0\n\n'
    '    const-string v4, "satsumaestro"\n\n'
    '    invoke-virtual {v2, v4}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z\n\n'
    '    move-result v2\n\n'
    '    if-nez v2, :goto_27\n\n'
    '    const v2, -0x5e03f485\n\n'
    '    invoke-virtual {v0, v2}, LO/p;->V(I)V\n\n'
    '    invoke-static {v3, v0, v1}, LZ1/Cf;->w(ILO/p;LZ1/p7;)V\n\n'
    '    invoke-virtual {v0, v3}, LO/p;->p(Z)V\n\n'
    '    goto :goto_28\n',
    'satsumaestro E settings screen',
)
patch_once(
    e_smali,
    '    :sswitch_data_0\n'
    '    .sparse-switch\n'
    '        -0x6e0c6bf0 -> :sswitch_6\n',
    '    :sswitch_data_0\n'
    '    .sparse-switch\n'
    '        -0x6e0c6bf0 -> :sswitch_6\n'
    '        -0x2949bc99 -> :sswitch_7\n',
    'satsumaestro E hash',
)

cf_smali = ROOT / 'smali/Z1/Cf.smali'
patch_once(
    cf_smali,
    '    iget-object v8, v15, LZ1/p7;->j:LU1/K1;\n',
    '    invoke-virtual {v15}, LZ1/p7;->M0()Ljava/lang/String;\n\n'
    '    move-result-object v2\n\n'
    '    const-string v7, "satsumaestro"\n\n'
    '    invoke-virtual {v2, v7}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z\n\n'
    '    move-result v2\n\n'
    '    if-nez v2, :cond_forge_oc_access\n\n'
    '    iget-object v8, v15, LZ1/p7;->st:LU1/K1;\n\n'
    '    goto :goto_forge_access\n\n'
    '    :cond_forge_oc_access\n'
    '    iget-object v8, v15, LZ1/p7;->j:LU1/K1;\n\n'
    '    :goto_forge_access\n',
    'satsumaestro Cf access k1',
)

print(f'patched smali files: {count}')
