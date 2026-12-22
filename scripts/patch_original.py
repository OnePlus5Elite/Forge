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

def insert_before(path, anchor, insertion, label, occurrence=1):
    if not path.exists():
        return
    t = path.read_text()
    if insertion in t:
        print(f'{label}: already applied')
        return
    start = 0
    for _ in range(occurrence):
        i = t.find(anchor, start)
        if i < 0:
            print(f'{label}: NOT FOUND')
            return
        start = i + 1
    path.write_text(t[:i] + insertion + t[i:])
    print(f'{label}: applied')


def write_smali(path, text, label):
    if path.exists() and path.read_text() == text:
        print(f'{label}: already applied')
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    print(f'{label}: applied')


def const_line(register, value):
    return f'    const-string {register}, "{smali_string(value)}"'


nexus_supplier_strings = [
    'Nexus-Agent — локальный и облачный CLI-агент внутри Linux Forge.',
    'Без Google-аккаунта: локальные и облачные модели настраиваются в CLI.',
    'Локальные модели или свой API-ключ',
    'Проверка установки Nexus-Agent и доступных моделей.',
    'Провайдер Nexus-Agent (необязательно)',
    'Проверка доступности nexus-agent.',
]
nxb_lines = [
    '.class public final LU1/NxB;',
    '.super Ljava/lang/Object;',
    '.source "SourceFile"',
    '',
    '# interfaces',
    '.implements Lq2/a;',
    '',
    '# instance fields',
    '.field public final d:I',
    '',
    '# direct methods',
    '.method public constructor <init>(I)V',
    '    .locals 0',
    '',
    '    invoke-direct {p0}, Ljava/lang/Object;-><init>()V',
    '',
    '    iput p1, p0, LU1/NxB;->d:I',
    '',
    '    return-void',
    '.end method',
    '',
    '# virtual methods',
    '.method public final a()Ljava/lang/Object;',
    '    .locals 1',
    '',
    const_line('v0', ''),
    '',
    '    iget p1, p0, LU1/NxB;->d:I',
    '',
    '    packed-switch p1, :pswitch_data_0',
    '',
    '    :goto_0',
    '    invoke-static {v0}, LQ1/i;->B(Ljava/lang/String;)Ljava/lang/String;',
    '',
    '    move-result-object v0',
    '',
    '    return-object v0',
    '',
]
for index, value in enumerate(nexus_supplier_strings):
    nxb_lines.extend([
        f'    :pswitch_{index}',
        const_line('v0', value),
        '',
        '    goto :goto_0',
        '',
    ])
nxb_lines.extend([
    '    nop',
    '',
    '    :pswitch_data_0',
    '    .packed-switch 0x0',
])
for index in range(len(nexus_supplier_strings)):
    nxb_lines.append(f'        :pswitch_{index}')
nxb_lines.extend([
    '    .end packed-switch',
    '.end method',
    '',
])
write_smali(ROOT / 'smali/U1/NxB.smali', '\n'.join(nxb_lines) + '\n', 'nexus supplier class')

nxa_lines = [
    '.class public final LU1/NxA;',
    '.super Ljava/lang/Object;',
    '.source "SourceFile"',
    '',
    '# interfaces',
    '.implements Lq2/c;',
    '',
    '# direct methods',
    '.method public constructor <init>()V',
    '    .locals 0',
    '',
    '    invoke-direct {p0}, Ljava/lang/Object;-><init>()V',
    '',
    '    return-void',
    '.end method',
    '',
    '# virtual methods',
    '.method public final i(Ljava/lang/Object;)Ljava/lang/Object;',
    '    .locals 4',
    '',
    '    move-object v0, p1',
    '',
    '    check-cast v0, LU1/b0;',
    '',
    const_line('v1', 'state'),
    '',
    '    invoke-static {v0, v1}, Lr2/i;->e(Ljava/lang/Object;Ljava/lang/String;)V',
    '',
    '    invoke-static {}, LT0/f;->T0()Le2/b;',
    '',
    '    move-result-object v1',
    '',
    const_line('v2', 'chat'),
    '',
    '    invoke-virtual {v1, v2}, Le2/b;->add(Ljava/lang/Object;)Z',
    '',
    '    move-result v2',
    '',
    '    iget-object v2, v0, LU1/b0;->a:Ljava/lang/String;',
    '',
    '    invoke-virtual {v1, v2}, Le2/b;->add(Ljava/lang/Object;)Z',
    '',
    '    move-result v2',
    '',
    '    iget-object v2, v0, LU1/b0;->b:Ljava/lang/String;',
    '',
    '    if-eqz v2, :cond_0',
    '',
    '    invoke-static {v2}, Lz2/j;->g0(Ljava/lang/CharSequence;)Z',
    '',
    '    move-result v3',
    '',
    '    if-nez v3, :cond_0',
    '',
    const_line('v3', '-p'),
    '',
    '    invoke-virtual {v1, v3}, Le2/b;->add(Ljava/lang/Object;)Z',
    '',
    '    move-result v3',
    '',
    '    invoke-virtual {v1, v2}, Le2/b;->add(Ljava/lang/Object;)Z',
    '',
    '    move-result v3',
    '',
    '    :cond_0',
    '    invoke-static {v1}, LT0/f;->Q0(Le2/b;)Le2/b;',
    '',
    '    move-result-object v1',
    '',
    '    return-object v1',
    '.end method',
    '',
]
write_smali(ROOT / 'smali/U1/NxA.smali', '\n'.join(nxa_lines) + '\n', 'nexus args class')

nx_lines = [
    '.class public final LU1/Nx;',
    '.super LU1/X;',
    '.source "SourceFile"',
    '',
    '# static fields',
    '.field public static final e:LU1/a0;',
    '',
    '# direct methods',
    '.method static constructor <clinit>()V',
    '    .locals 23',
    '',
    const_line('v0', '/root/.local/bin/nexus-agent'),
    '',
    '    invoke-static {v0}, LT0/f;->d1(Ljava/lang/Object;)Ljava/util/List;',
    '',
    '    move-result-object v6',
    '',
    '    new-instance v19, LU1/k0;',
    '',
    '    const/4 v1, 0x0',
    '',
    '    invoke-static {}, LT0/f;->T0()Le2/b;',
    '',
    '    move-result-object v2',
    '',
    '    new-instance v3, LU1/e0;',
    '',
    '    const/4 v0, 0x0',
    '',
    '    invoke-direct {v3, v0}, LU1/e0;-><init>(I)V',
    '',
    '    new-instance v4, LU1/NxB;',
    '',
    '    const/4 v0, 0x5',
    '',
    '    invoke-direct {v4, v0}, LU1/NxB;-><init>(I)V',
    '',
    '    const/4 v5, 0x0',
    '',
    '    move-object/from16 v0, v19',
    '',
    '    invoke-direct/range {v0 .. v5}, LU1/k0;-><init>(Ljava/util/List;Ljava/util/List;LU1/e0;Lq2/a;I)V',
    '',
    '    new-instance v0, LU1/a0;',
    '',
]
for register, selector in (('v7', 0), ('v8', 1), ('v9', 2), ('v11', 3), ('v13', 4)):
    nx_lines.extend([
        f'    new-instance {register}, LU1/NxB;',
        '',
        f'    const/4 v1, 0x{selector}',
        '',
        f'    invoke-direct {{{register}, v1}}, LU1/NxB;-><init>(I)V',
        '',
    ])
for register in ('v16', 'v17', 'v18', 'v20'):
    nx_lines.extend([
        '    invoke-static {}, LT0/f;->T0()Le2/b;',
        '',
        f'    move-result-object {register}',
        '',
    ])
nx_lines.extend([
    '    new-instance v21, LU1/NxA;',
    '',
    '    invoke-direct/range {v21 .. v21}, LU1/NxA;-><init>()V',
    '',
    '    const/4 v10, 0x0',
    '',
    '    const/4 v14, 0x0',
    '',
    '    const/16 v15, 0x5a',
    '',
    const_line('v12', 'https://pypi.org/project/nexus-agent-ai'),
    '',
    const_line('v2', 'nexus'),
    '',
    const_line('v3', 'Nexus-Agent'),
    '',
    const_line('v4', 'nexus-agent-ai'),
    '',
    const_line('v5', 'nexus-agent'),
    '',
    '    const/high16 v22, 0x100000',
    '',
    '    move-object v1, v0',
    '',
    '    invoke-direct/range {v1 .. v22}, LU1/a0;-><init>(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;Ljava/util/List;Lq2/a;Lq2/a;Lq2/a;Ljava/lang/String;Lq2/a;Ljava/lang/String;Lq2/a;Ljava/lang/Integer;ILjava/util/List;Ljava/util/List;Ljava/util/List;LU1/k0;Ljava/util/List;Lq2/c;I)V',
    '',
    '    sput-object v0, LU1/Nx;->e:LU1/a0;',
    '',
    '    return-void',
    '.end method',
    '',
    '# virtual methods',
    '.method public constructor <init>(LW1/v0;LA0/T0;)V',
    '    .locals 0',
    '',
    '    invoke-direct {p0, p1, p2}, LU1/X;-><init>(LW1/v0;LA0/T0;LU1/a0;)V',
    '',
    '    return-void',
    '.end method',
    '',
    '.method public final f()Ljava/lang/String;',
    '    .locals 1',
    '',
    const_line('v0', 'Установите Nexus-Agent в Ágora.'),
    '',
    '    invoke-static {v0}, LQ1/i;->B(Ljava/lang/String;)Ljava/lang/String;',
    '',
    '    move-result-object v0',
    '',
    '    return-object v0',
    '.end method',
    '',
])
write_smali(ROOT / 'smali/U1/Nx.smali', '\n'.join(nx_lines) + '\n', 'nexus agent class')

j0_smali = ROOT / 'smali/U1/j0.smali'
patch_once(
    j0_smali,
    '''    const-string v3, "hefesto-local"

    filled-new-array {v0, v1, v2, v3}, [Ljava/lang/String;
''',
    '''    const-string v3, "hefesto-local"

    const-string v4, "nexus"

    filled-new-array {v0, v1, v2, v3, v4}, [Ljava/lang/String;
''',
    'nexus agent id set',
)

p7_smali = ROOT / 'smali/Z1/p7.smali'
patch_after(
    p7_smali,
    '.method public constructor <init>(Landroid/app/Application;)V',
    '    .locals 23',
    '    .locals 24',
    'nexus constructor locals',
    window=80,
)
patch_once(
    p7_smali,
    '.field public final q:Ljava/util/List;\n',
    '.field public final q:Ljava/util/List;\n\n.field public final nx:LU1/Nx;\n',
    'nexus agent field',
)
insert_after(
    p7_smali,
    '    iput-object v0, v1, LZ1/p7;->p:LU1/A0;\n',
    '''
    new-instance v0, LU1/Nx;

    iget-object v12, v1, LZ1/p7;->e:LW1/v0;

    iget-object v13, v1, LZ1/p7;->i:LU1/E;

    iget-object v13, v13, LU1/E;->b:LA0/T0;

    invoke-direct {v0, v12, v13}, LU1/Nx;-><init>(LW1/v0;LA0/T0;)V

    iput-object v0, v1, LZ1/p7;->nx:LU1/Nx;
''',
    'nexus agent construction',
)
patch_once(
    p7_smali,
    '''    iget-object v0, v1, LZ1/p7;->h:LU1/K;

    iget-object v8, v1, LZ1/p7;->p:LU1/A0;

    iget-object v9, v1, LZ1/p7;->i:LU1/E;

    iget-object v10, v1, LZ1/p7;->j:LU1/K1;

    const/4 v11, 0x4

    new-array v11, v11, [LU1/i0;

    aput-object v0, v11, v4

    aput-object v8, v11, v7

    aput-object v9, v11, v5

    aput-object v10, v11, v3

    invoke-static {v11}, Ld2/o;->A1([Ljava/lang/Object;)Ljava/util/List;

    move-result-object v0

    iput-object v0, v1, LZ1/p7;->q:Ljava/util/List;
''',
    '''    iget-object v0, v1, LZ1/p7;->h:LU1/K;

    iget-object v8, v1, LZ1/p7;->p:LU1/A0;

    iget-object v9, v1, LZ1/p7;->i:LU1/E;

    iget-object v10, v1, LZ1/p7;->j:LU1/K1;

    iget-object v12, v1, LZ1/p7;->nx:LU1/Nx;

    const/4 v11, 0x5

    new-array v11, v11, [LU1/i0;

    aput-object v0, v11, v4

    aput-object v8, v11, v7

    aput-object v9, v11, v5

    aput-object v10, v11, v3

    const/4 v13, 0x4

    aput-object v12, v11, v13

    invoke-static {v11}, Ld2/o;->A1([Ljava/lang/Object;)Ljava/util/List;

    move-result-object v0

    iput-object v0, v1, LZ1/p7;->q:Ljava/util/List;
''',
    'nexus agent list',
)
patch_once(
    p7_smali,
    '''    const-string v19, "qwen"

    const-string v20, "codex"

    const-string v15, "antigravity"

    const-string v16, "opencode"

    const-string v17, "gemini"

    const-string v18, "kimi"

    const-string v21, "copilot"

    const-string v22, "hefesto-local"

    filled-new-array/range {v15 .. v22}, [Ljava/lang/String;
''',
    '''    const-string v19, "qwen"

    const-string v20, "codex"

    const-string v15, "antigravity"

    const-string v16, "opencode"

    const-string v17, "gemini"

    const-string v18, "kimi"

    const-string v21, "copilot"

    const-string v22, "hefesto-local"

    const-string v23, "nexus"

    filled-new-array/range {v15 .. v23}, [Ljava/lang/String;
''',
    'nexus agent set M',
)
insert_before(
    p7_smali,
    '    nop\n\n    :sswitch_data_0\n    .sparse-switch\n        -0x4a7a6dcb -> :sswitch_5',
    '''    :sswitch_6
    const-string v0, "nexus"

    invoke-virtual {p1, v0}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result p1

    if-nez p1, :goto_0

    iget-object p1, p0, LZ1/p7;->nx:LU1/Nx;

    invoke-virtual {p1, p2}, LU1/X;->B(Ljava/lang/String;)V

    goto :goto_1

''',
    'nexus model setter case',
    occurrence=1,
)
insert_before(
    p7_smali,
    '    nop\n\n    :sswitch_data_0\n    .sparse-switch\n        -0x4a7a6dcb -> :sswitch_5',
    '''    :sswitch_6
    const-string v0, "nexus"

    invoke-virtual {p1, v0}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result p1

    if-nez p1, :goto_0

    iget-object p1, p0, LZ1/p7;->nx:LU1/Nx;

    invoke-virtual {p1}, LU1/X;->s()Ljava/lang/String;

    move-result-object p1

    if-nez p1, :cond_1

    goto :goto_0

''',
    'nexus model getter case',
    occurrence=2,
)
patch_after(
    p7_smali,
    '    goto :goto_1\n\n    nop\n\n    :sswitch_data_0\n    .sparse-switch\n        -0x4a7a6dcb -> :sswitch_5',
    '''        0x323b7a -> :sswitch_2
        0x38ce7dcc -> :sswitch_1
''',
    '''        0x323b7a -> :sswitch_2
        0x63dd3ff -> :sswitch_6
        0x38ce7dcc -> :sswitch_1
''',
    'nexus model setter switch',
    window=300,
)
patch_after(
    p7_smali,
    '    goto :goto_0\n\n    nop\n\n    :sswitch_data_0\n    .sparse-switch\n        -0x4a7a6dcb -> :sswitch_5',
    '''        0x323b7a -> :sswitch_2
        0x38ce7dcc -> :sswitch_1
''',
    '''        0x323b7a -> :sswitch_2
        0x63dd3ff -> :sswitch_6
        0x38ce7dcc -> :sswitch_1
''',
    'nexus model getter switch',
    window=300,
)

jb_smali = ROOT / 'smali/Z1/Jb.smali'
patch_once(
    jb_smali,
    '''    const-string p0, "OpenCode"

    goto :goto_0

    :cond_1
    sget-object p0, LT1/G;->a:LT1/G;
''',
    '''    const-string p0, "OpenCode"

    goto :goto_0

    :cond_1
    const-string v0, "nexus"

    invoke-static {p0, v0}, Lr2/i;->a(Ljava/lang/Object;Ljava/lang/Object;)Z

    move-result v0

    if-eqz v0, :cond_forge_nexus

    const-string p0, "Nexus-Agent"

    goto :goto_0

    :cond_forge_nexus
    sget-object p0, LT1/G;->a:LT1/G;
''',
    'nexus agent label',
)

print(f'patched smali files: {count}')
