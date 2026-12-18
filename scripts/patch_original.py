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

url_replacements = (
    ('https://api.github.com/repos/ortiz1022009/Hefesto', 'https://api.github.com/repos/OnePlus5Elite/Forge'),
    ('https://github.com/ortiz1022009/Hefesto', 'https://github.com/OnePlus5Elite/Forge'),
    ('https://ortiz1022009.github.io/Hefesto', 'https://oneplus5elite.github.io/Forge'),
    ('github.com/ortiz1022009/Hefesto', 'github.com/OnePlus5Elite/Forge'),
    ('https://github.com/ortiz1022009', 'https://github.com/OnePlus5Elite'),
)

label_replacements = 0
url_replacements_done = 0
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
        lines = [
            line.replace('Hefesto', 'Forge') if 'const-string' in line else line
            for line in text.splitlines(keepends=True)
        ]
        text = ''.join(lines)
        label_replacements += original.count('Hefesto') - text.count('Hefesto')
        if text != original:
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

print('patched', decoded, 'labels', label_replacements, 'urls', url_replacements_done)
