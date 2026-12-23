"""Validate native Intel Mac artifact and assemble its user-facing installer."""
import hashlib
import json
import plistlib
import shutil
import struct
import zipfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
state=json.loads((ROOT/'deliverables/macos-intel-build-state.json').read_text())
source=ROOT/state['output_root']/'ChiikawaPet-macOS-x86_64'
environment=(source/'macos-build-environment.txt').read_text()
assert state['sha'] in environment, 'Artifact source commit differs from requested build'
report=json.loads((source/'macos-x86_64-check.json').read_text())
assert report['architecture']=='x86_64'
assert all(report[key] for key in ('success','pat_response','santa_hat_all_seven','bubble_does_not_cover_pet','independent_clock','close_keeps_art','settings_open','idle_api_available'))
for line in (source/'macOS-x86_64-SHA256.txt').read_text().splitlines():
    digest,name=line.split(None,1)
    assert hashlib.sha256((source/Path(name.strip()).name).read_bytes()).hexdigest()==digest
with zipfile.ZipFile(source/'ChiikawaPet-macOS-x86_64.zip') as zipped:
    names={(i.filename if i.flag_bits&0x800 else i.filename.encode('cp437').decode('utf-8')):i for i in zipped.infolist()}
    executable=next(n for n in names if n.endswith('.app/Contents/MacOS/ChiikawaPet'))
    with zipped.open(names[executable]) as file:assert struct.unpack('<II',file.read(8))==(0xfeedfacf,0x1000007)
    plist=next(n for n in names if n.endswith('.app/Contents/Info.plist'))
    assert plistlib.loads(zipped.read(names[plist]))['CFBundleShortVersionString']=='1.0.1'
    hat=next(n for n in names if n.endswith('/santa-hat.png'))
    assert zipped.read(names[hat])==(ROOT/'assets/chiikawa/processed/santa-hat.png').read_bytes()
    for extension in ('html','txt'):
        guide=next(n for n in names if n.endswith('.app/Contents/Resources/使用说明.'+extension))
        assert zipped.read(names[guide]).replace(b'\r\n',b'\n')==(ROOT/'packaging'/('使用说明.'+extension)).read_bytes().replace(b'\r\n',b'\n')
dmg=source/'ChiikawaPet-macOS-x86_64.dmg'
with dmg.open('rb') as file:file.seek(-512,2);assert file.read(4)==b'koly'
stage=ROOT/'deliverables/ChiikawaPet-Mac-Intel-Christmas-OnHead';stage.mkdir(exist_ok=True)
for file in (dmg,source/'macos-x86_64-check.json',source/'macos-build-environment.txt',ROOT/'packaging/使用说明.html',ROOT/'packaging/使用说明.txt',ROOT/'docs/christmas/worn-on-crown-preview.png'):
    shutil.copy2(file,stage/file.name)
(stage/'SHA256SUMS.txt').write_text('\n'.join(hashlib.sha256(f.read_bytes()).hexdigest()+'  '+f.name for f in stage.iterdir() if f.is_file() and f.name!='SHA256SUMS.txt')+'\n',encoding='utf-8')
output=ROOT/'deliverables/ChiikawaPet-Mac-Intel-Christmas-OnHead.zip'
with zipfile.ZipFile(output,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=1) as zipped:
    for file in stage.iterdir():zipped.write(file,stage.name+'/'+file.name)
with zipfile.ZipFile(output) as zipped:assert zipped.testzip() is None
verification={'check':report,'native_intel_verified':True,'bundled_hat_and_guide_verified':True,'zip':str(output),'bytes':output.stat().st_size,'sha256':hashlib.sha256(output.read_bytes()).hexdigest()}
(ROOT/'docs/christmas/intel-release.json').write_text(json.dumps(verification,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(verification,ensure_ascii=False,indent=2))
