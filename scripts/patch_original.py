import os
import re
import shutil
import sys

repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
decoded = sys.argv[1]

strings_path = os.path.join(decoded, 'res/values/strings.xml')
with open(strings_path, 'r', encoding='utf-8') as handle:
    strings = handle.read()
strings, count = re.subn(
    r'(<string name="app_name">)[^<]*(</string>)',
    r'\1Forge\2',
    strings,
)
if count != 1:
    raise SystemExit(f'app_name replacements: {count}')
with open(strings_path, 'w', encoding='utf-8') as handle:
    handle.write(strings)

logo_source = os.path.join(repo, 'logo_forge.png')
for name in (
    'res/drawable-nodpi/ic_launcher_art.png',
    'res/drawable-nodpi/logo_hefesto.png',
    'res/drawable-nodpi/logo_hefesto_yunque.png',
):
    target = os.path.join(decoded, name)
    if not os.path.isfile(target):
        raise SystemExit(f'missing logo target: {target}')
    shutil.copyfile(logo_source, target)

package = 'com.forge.better.hefesto'
manifest_path = os.path.join(decoded, 'AndroidManifest.xml')
with open(manifest_path, 'r', encoding='utf-8') as handle:
    manifest = handle.read()
for old, new, expected in (
    ('package="com.ortiz.droidagent"', f'package="{package}"', 1),
    ('com.ortiz.droidagent.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION', f'{package}.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION', 2),
    ('com.ortiz.droidagent.files', f'{package}.files', 1),
    ('com.ortiz.droidagent.androidx-startup', f'{package}.androidx-startup', 1),
):
    if manifest.count(old) != expected:
        raise SystemExit(f'manifest replacements for {old}: {manifest.count(old)}')
    manifest = manifest.replace(old, new)
with open(manifest_path, 'w', encoding='utf-8') as handle:
    handle.write(manifest)

url_replacements = (
    ('https://api.github.com/repos/ortiz1022009/Hefesto', 'https://api.github.com/repos/OnePlus5Elite/Forge'),
    ('https://github.com/ortiz1022009/Hefesto', 'https://github.com/OnePlus5Elite/Forge'),
    ('https://ortiz1022009.github.io/Hefesto', 'https://oneplus5elite.github.io/Forge'),
    ('github.com/ortiz1022009/Hefesto', 'github.com/OnePlus5Elite/Forge'),
    ('https://github.com/ortiz1022009', 'https://github.com/OnePlus5Elite'),
)

label_replacements = 0
url_replacements_done = 0
package_replacements = 0
for root, _, files in os.walk(os.path.join(decoded, 'smali')):
    for name in files:
        if not name.endswith('.smali'):
            continue
        path = os.path.join(root, name)
        with open(path, 'r', encoding='utf-8') as handle:
            text = handle.read()
        original = text
        for old, new in url_replacements:
            count = text.count(old)
            if count:
                text = text.replace(old, new)
                url_replacements_done += count
        lines = []
        for line in text.splitlines(keepends=True):
            if 'const-string' in line:
                package_replacements += line.count('com.ortiz.droidagent')
                line = line.replace('com.ortiz.droidagent', package)
                line = line.replace('Hefesto', 'Forge')
            lines.append(line)
        text = ''.join(lines)
        label_replacements += original.count('Hefesto') - text.count('Hefesto')
        if text != original:
            with open(path, 'w', encoding='utf-8') as handle:
                handle.write(text)

theme_patches = {
    'smali/T1/b.smali': (
        ('''    sget-object v0, LO/T;->i:LO/T;

    const-string v1, "system"

    invoke-static {v1, v0}, LO/d;->O(Ljava/lang/Object;LO/I0;)LO/g0;

    move-result-object v2

    sput-object v2, LT1/b;->c:LO/g0;
''', '''    sget-object v0, LO/T;->i:LO/T;

    const-string v1, "dark"

    invoke-static {v1, v0}, LO/d;->O(Ljava/lang/Object;LO/I0;)LO/g0;

    move-result-object v2

    sput-object v2, LT1/b;->c:LO/g0;
''', 1),
        ('''    move-result-object v3

    sput-object v3, LT1/b;->d:LO/g0;

    invoke-static {v1, v0}, LO/d;->O(Ljava/lang/Object;LO/I0;)LO/g0;

    move-result-object v1

    sput-object v1, LT1/b;->e:LO/g0;
''', '''    move-result-object v3

    sput-object v3, LT1/b;->d:LO/g0;

    const-string v1, "system"

    invoke-static {v1, v0}, LO/d;->O(Ljava/lang/Object;LO/I0;)LO/g0;

    move-result-object v1

    sput-object v1, LT1/b;->e:LO/g0;
''', 1),
        ('''    invoke-static {v1, v0}, LO/d;->O(Ljava/lang/Object;LO/I0;)LO/g0;

    move-result-object v4

    sput-object v4, LT1/b;->n:LO/g0;
''', '''    invoke-static {v1, v0}, LO/d;->O(Ljava/lang/Object;LO/I0;)LO/g0;

    move-result-object v4

    const-string v4, "redondo"

    sput-object v4, LT1/b;->n:LO/g0;
''', 1),
        ('''    invoke-static {v3, v0}, LO/d;->O(Ljava/lang/Object;LO/I0;)LO/g0;

    move-result-object v4

    sput-object v4, LT1/b;->o:LO/g0;
''', '''    sget-object v3, Ljava/lang/Boolean;->FALSE:Ljava/lang/Boolean;

    invoke-static {v3, v0}, LO/d;->O(Ljava/lang/Object;LO/I0;)LO/g0;

    move-result-object v4

    sput-object v4, LT1/b;->o:LO/g0;

    sget-object v3, Ljava/lang/Boolean;->TRUE:Ljava/lang/Boolean;
''', 1),
        ('''    invoke-static {v1, v0}, LO/d;->O(Ljava/lang/Object;LO/I0;)LO/g0;

    move-result-object v4

    sput-object v4, LT1/b;->r:LO/g0;
''', '''    invoke-static {v1, v0}, LO/d;->O(Ljava/lang/Object;LO/I0;)LO/g0;

    move-result-object v4

    const-string v4, "suave"

    sput-object v4, LT1/b;->r:LO/g0;
''', 1),
        ('''    invoke-static {v2, v0}, LO/d;->O(Ljava/lang/Object;LO/I0;)LO/g0;

    move-result-object v4

    sput-object v4, LT1/b;->s:LO/g0;
''', '''    sget-object v2, Ljava/lang/Boolean;->TRUE:Ljava/lang/Boolean;

    invoke-static {v2, v0}, LO/d;->O(Ljava/lang/Object;LO/I0;)LO/g0;

    move-result-object v4

    sput-object v4, LT1/b;->s:LO/g0;

    sget-object v2, Ljava/lang/Boolean;->FALSE:Ljava/lang/Boolean;
''', 1),
        ('    const v4, -0x45a5cd\n', '    const v4, -0xff0100\n', 1),
        ('    const-string v4, "paleta"\n', '    const-string v4, "personalizado"\n', 1),
    ),
    'smali/com/ortiz/droidagent/MainActivity.smali': (
        ('''    const-string v8, "theme"

    const-string v9, "system"

    invoke-interface {v0, v8, v9}, Landroid/content/SharedPreferences;->getString(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
''', '''    const-string v8, "theme"

    const-string v9, "dark"

    invoke-interface {v0, v8, v9}, Landroid/content/SharedPreferences;->getString(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
''', 1),
        ('''    const-string v8, "language"

    invoke-interface {v0, v8, v9}, Landroid/content/SharedPreferences;->getString(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
''', '''    const-string v8, "language"

    const-string v9, "system"

    invoke-interface {v0, v8, v9}, Landroid/content/SharedPreferences;->getString(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
''', 1),
        ('''    const-string v8, "radius"

    invoke-interface {v0, v8, v9}, Landroid/content/SharedPreferences;->getString(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
''', '''    const-string v8, "radius"

    const-string v9, "redondo"

    invoke-interface {v0, v8, v9}, Landroid/content/SharedPreferences;->getString(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
''', 1),
        ('''    const-string v8, "gradientBackground"

    invoke-interface {v0, v8, v7}, Landroid/content/SharedPreferences;->getBoolean(Ljava/lang/String;Z)Z
''', '''    const-string v8, "gradientBackground"

    const/4 v7, 0x0

    invoke-interface {v0, v8, v7}, Landroid/content/SharedPreferences;->getBoolean(Ljava/lang/String;Z)Z
''', 1),
        ('''    const-string v8, "gradientIntensity"

    invoke-interface {v0, v8, v9}, Landroid/content/SharedPreferences;->getString(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
''', '''    const-string v8, "gradientIntensity"

    const-string v9, "suave"

    invoke-interface {v0, v8, v9}, Landroid/content/SharedPreferences;->getString(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
''', 1),
        ('''    const-string v8, "amoled"

    invoke-interface {v0, v8, v4}, Landroid/content/SharedPreferences;->getBoolean(Ljava/lang/String;Z)Z
''', '''    const-string v8, "amoled"

    const/4 v7, 0x1

    invoke-interface {v0, v8, v7}, Landroid/content/SharedPreferences;->getBoolean(Ljava/lang/String;Z)Z
''', 1),
        ('    const v10, -0x45a5cd\n', '    const v10, -0xff0100\n', 1),
        ('    const-string v10, "paleta"\n', '    const-string v10, "personalizado"\n', 1),
        ('''    const-string v8, "chatTamano"

    invoke-interface {v0, v8, v9}, Landroid/content/SharedPreferences;->getString(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
''', '''    const-string v8, "chatTamano"

    const-string v9, "normal"

    invoke-interface {v0, v8, v9}, Landroid/content/SharedPreferences;->getString(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
''', 1),
    ),
    'smali/T1/G.smali': (
        ('    const-string v2, "app"\n', '    const-string v2, "serif"\n', 2),
        ('    const-string v5, "app"\n', '    const-string v5, "serif"\n', 1),
        ('    const-string v5, "sobria"\n', '    const-string v5, "fragua"\n', 1),
        ('    const-string v1, "sobria"\n', '    const-string v1, "fragua"\n', 1),
        ('    const-string v7, "sobria"\n', '    const-string v7, "fragua"\n', 1),
    ),
    'smali/T1/P0.smali': (
        ('    const-string v0, "system"\n', '    const-string v0, "dark"\n', 1),
        ('    const-string v10, "paleta"\n', '    const-string v10, "personalizado"\n', 1),
        ('    const-string v7, "normal"\n', '    const-string v7, "redondo"\n', 1),
        ('''    const-string v15, "gradientIntensity"

    invoke-direct {v9, v15, v7}, Lc2/g;-><init>(Ljava/lang/Object;Ljava/lang/Object;)V
''', '''    const-string v15, "gradientIntensity"

    const-string v7, "suave"

    invoke-direct {v9, v15, v7}, Lc2/g;-><init>(Ljava/lang/Object;Ljava/lang/Object;)V
''', 1),
        ('''    move-object/from16 v16, v15

    sget-object v15, Ljava/lang/Boolean;->TRUE:Ljava/lang/Boolean;

    move-object/from16 v17, v8
''', '''    move-object/from16 v16, v15

    sget-object v15, Ljava/lang/Boolean;->FALSE:Ljava/lang/Boolean;

    move-object/from16 v17, v8
''', 1),
        ('''    const-string v15, "amoled"

    invoke-direct {v7, v15, v0}, Lc2/g;-><init>(Ljava/lang/Object;Ljava/lang/Object;)V

    move-object/from16 v22, v10
''', '''    const-string v15, "amoled"

    sget-object v0, Ljava/lang/Boolean;->TRUE:Ljava/lang/Boolean;

    invoke-direct {v7, v15, v0}, Lc2/g;-><init>(Ljava/lang/Object;Ljava/lang/Object;)V

    move-object/from16 v22, v10

    sget-object v0, Ljava/lang/Boolean;->FALSE:Ljava/lang/Boolean;
''', 1),
        ('    const-string v9, "app"\n', '    const-string v9, "serif"\n', 1),
    ),
    'smali/Z1/un.smali': (
        ('    const-string v6, ".hefesto-tema"\n', '    const-string v6, ".forge-tema.json"\n', 1),
    ),
    'smali/Z1/qm.smali': (
        ('    const-string v8, ".hefesto-tema"\n', '    const-string v8, ".forge-tema.json"\n', 1),
    ),
}
for rel, replacements in theme_patches.items():
    path = os.path.join(decoded, rel)
    with open(path, 'r', encoding='utf-8') as handle:
        text = handle.read()
    for old, new, expected in replacements:
        count = text.count(old)
        if count != expected:
            raise SystemExit(f'{rel} theme patch count {count}, expected {expected}: {old[:60]}')
        text = text.replace(old, new)
    with open(path, 'w', encoding='utf-8') as handle:
        handle.write(text)

log_level_path = os.path.join(decoded, 'smali/U1/l1.smali')
with open(log_level_path, 'r', encoding='utf-8') as handle:
    smali = handle.read()
old_level = '    const-string v11, "ERROR"'
new_level = '    const-string v11, "error"'
if smali.count(old_level) != 1:
    raise SystemExit(f'log level replacements: {smali.count(old_level)}')
with open(log_level_path, 'w', encoding='utf-8') as handle:
    handle.write(smali.replace(old_level, new_level))

print('patched', decoded, 'labels', label_replacements, 'urls', url_replacements_done, 'package', package_replacements)
