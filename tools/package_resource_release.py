"""Deliver only verified Windows artifacts and the requested alpha cutouts."""
import hashlib
import json
import shutil
import zipfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
RELEASE=ROOT/'deliverables/1.02-new-art'
DOC=ROOT/'docs/resource-refresh'
for name in ('soak-result','bundle-audit','installer-check','independence-result'):
    assert json.loads((DOC/(name+'.json')).read_text(encoding='utf-8'))['success'],name
check=json.loads((DOC/'installed-app-check.json').read_text(encoding='utf-8'))
assert check['success'] and check['asset_version']=='1.0.2' and check['new_assets_only']
stage=RELEASE/'Windows-1.02';stage.mkdir(exist_ok=True)
for source in (RELEASE/'windows/ChiikawaPet-Windows-1.02-Setup.exe',
               ROOT/'packaging/使用说明.html',ROOT/'packaging/使用说明.txt',
               DOC/'runtime-pet-and-bubble.png',DOC/'registered-preview.png'):
    shutil.copy2(source,stage/source.name)
(stage/'验证摘要.txt').write_text('吉伊卡哇1.02新素材版\n7张透明新图、20个新身体图集。旧图、旧帽、原始JPG、私人配置均未打包。\n87项源码回归通过；915秒真实运行，三轮五分钟换图及问候正常。\nWindows构建、隔离安装/启动/卸载及源码resource不可访问测试通过。\n当前系统及进程级DPI检查通过；真实混合DPI多屏、休眠硬件、macOS1.02未验证。\n',encoding='utf-8')
(stage/'SHA256SUMS.txt').write_text('\n'.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.name for p in sorted(stage.iterdir()) if p.is_file() and p.name!='SHA256SUMS.txt')+'\n',encoding='utf-8')
output=RELEASE/'ChiikawaPet-Windows-1.02.zip'
with zipfile.ZipFile(output,'w',zipfile.ZIP_DEFLATED,compresslevel=1) as zipped:
    for path in stage.iterdir():zipped.write(path,stage.name+'/'+path.name)
alpha=RELEASE/'Chiikawa-Transparent-PNGs.zip'
with zipfile.ZipFile(alpha,'w',zipfile.ZIP_DEFLATED,compresslevel=1) as zipped:
    for path in (ROOT/'resource/cutouts').glob('*.png'):zipped.write(path,path.name)
    zipped.write(DOC/'inventory.json','素材映射.json')
records=[]
for path in (output,alpha,RELEASE/'windows/ChiikawaPet-Windows-1.02-Setup.exe'):
    if path.suffix=='.zip':
        with zipfile.ZipFile(path) as zipped:assert zipped.testzip() is None
    records.append({'file':str(path.relative_to(ROOT)),'bytes':path.stat().st_size,
                    'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
(RELEASE/'SHA256SUMS.txt').write_text('\n'.join(r['sha256']+'  '+r['file'] for r in records)+'\n',encoding='utf-8')
result={'version':'1.02','windows_verified':True,'macos_verified':False,'files':records}
(DOC/'release.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False,indent=2))
