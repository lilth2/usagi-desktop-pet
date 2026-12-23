"""Audit the built archive against the exact public runtime allowlist."""
import hashlib
import json
from pathlib import Path
from PyInstaller.archive.readers import CArchiveReader

ROOT=Path(__file__).resolve().parents[1]
executable=ROOT/'deliverables/1.02-new-art/bin/ChiikawaPet.exe'
archive=CArchiveReader(str(executable))
names={name.replace('\\','/'):name for name in archive.toc}
expected={p.relative_to(ROOT).as_posix():p for p in (ROOT/'resource/runtime').rglob('*') if p.is_file()}
actual={name for name in names if name.startswith('resource/')}
assert actual==set(expected),'The bundle contains missing or unexpected resource files'
for name,path in expected.items():
    assert hashlib.sha256(archive.extract(names[name])).digest()==hashlib.sha256(path.read_bytes()).digest(),name
assert not any(name.startswith(('assets/chiikawa/','backups/','resource/originals/','resource/cutouts/')) for name in names)
assert not any(name.rsplit('/',1)[-1] in ('settings.json','settings.json.bak') for name in names)
modules=archive.open_embedded_archive('PYZ.pyz').toc
assert 'costume' not in modules
assert 'tools.author_body_animation' not in modules
result={'success':True,'runtime_files':len(actual),'all_runtime_bytes_match_manifest_inputs':True,
        'old_art_bundled':False,'old_hat_module_bundled':False,'originals_bundled':False,
        'private_config_bundled':False,'resource_files':sorted(actual),
        'executable_sha256':hashlib.sha256(executable.read_bytes()).hexdigest()}
(ROOT/'docs/resource-refresh/bundle-audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in result.items() if k!='resource_files'}))
