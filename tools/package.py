"""Build dist/current/MO2_PDA_theme_by_Expand_<version>.zip. The version comes from the README title."""
from pathlib import Path
import re
import zipfile

root=Path(__file__).resolve().parents[1]
version=re.match(r'# .* (\d+\.\d+\.\d+)\s',(root/'README.md').read_text('utf-8')).group(1)
for sheet in (root/'stylesheets').glob('*.qss'):
    assert f'/* PDA by Expand {version} */' in sheet.read_text('utf-8'), sheet
assert f'## {version}\n' in (root/'CHANGELOG.md').read_text('utf-8')
files=[root/n for n in ('CHANGELOG.md','LICENSE','README.md')]
files+=sorted((root/'plugins').glob('*.py'))+sorted(p for p in (root/'stylesheets').rglob('*') if p.is_file())
target=root.parents[1]/'dist/current'/f'MO2_PDA_theme_by_Expand_{version}.zip'
with zipfile.ZipFile(target,'x',zipfile.ZIP_DEFLATED) as pack:
    for path in files:
        pack.write(path,path.relative_to(root).as_posix())
print(target,len(files))
