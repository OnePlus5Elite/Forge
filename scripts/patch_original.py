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

icon_path = os.path.join(decoded, 'res/drawable-nodpi/ic_launcher_art.png')
if not os.path.isfile(icon_path):
    raise SystemExit(f'missing icon: {icon_path}')
shutil.copyfile(os.path.join(repo, 'ic_launcher_art.png'), icon_path)

internal_logo_path = os.path.join(decoded, 'res/drawable-nodpi/logo_hefesto.png')
if not os.path.isfile(internal_logo_path):
    raise SystemExit(f'missing internal logo: {internal_logo_path}')
shutil.copyfile(os.path.join(repo, 'logo_forge.png'), internal_logo_path)

log_level_path = os.path.join(decoded, 'smali/U1/l1.smali')
with open(log_level_path, 'r', encoding='utf-8') as handle:
    smali = handle.read()
old_level = '    const-string v11, "ERROR"'
new_level = '    const-string v11, "error"'
if smali.count(old_level) != 1:
    raise SystemExit(f'log level replacements: {smali.count(old_level)}')
with open(log_level_path, 'w', encoding='utf-8') as handle:
    handle.write(smali.replace(old_level, new_level))

print('patched', decoded)
