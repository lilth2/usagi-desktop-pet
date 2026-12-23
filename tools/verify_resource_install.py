"""Install/uninstall in a dedicated directory with isolated app self-check data."""
import hashlib
import json
import subprocess
import sys
import winreg
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
release=ROOT/'deliverables/1.02-new-art'
target=(release/'install-test').resolve()
assert target.is_relative_to(ROOT.resolve())
installer=release/'windows/ChiikawaPet-Windows-1.02-Setup.exe'
report_path=ROOT/'docs/resource-refresh/installer-check.json'
try:
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER,r'Software\Microsoft\Windows\CurrentVersion\Uninstall\{D23FE866-3582-4542-A01A-61BB0702A413}_is1'):
        raise RuntimeError('Existing app registration found: refusing to replace it during an isolated test.')
except FileNotFoundError:
    pass
result={'success':False,'private_config_read_by_test':False,'test_directory':str(target)}
try:
    args=[str(installer),'/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART','/SP-',
          '/NOICONS','/MERGETASKS=!desktopicon','/DIR='+str(target),
          '/LOG='+str(release/'install-test.log')]
    result['install_exit_code']=subprocess.run(args,timeout=120).returncode
    assert result['install_exit_code']==0
    exe=target/'ChiikawaPet.exe'
    assert hashlib.sha256(exe.read_bytes()).digest()==hashlib.sha256((release/'bin/ChiikawaPet.exe').read_bytes()).digest()
    for ext in ('html','txt'):
        assert (target/('使用说明.'+ext)).read_bytes()==(ROOT/'packaging'/('使用说明.'+ext)).read_bytes()
    result['installed_executable_matches_build']=True
    result['bundled_guide_matches']=True
    check=ROOT/'docs/resource-refresh/installed-app-check.json'
    result['installed_app_exit_code']=subprocess.run([sys.executable,str(ROOT/'packaging/run_package_check.py'),str(exe),str(check)],timeout=140).returncode
    data=json.loads(check.read_text(encoding='utf-8'))
    assert data['success'] and data['new_assets_only'] and data['asset_version']=='1.0.2'
    assert result['installed_app_exit_code']==0
    result['success']=True
finally:
    uninstaller=target/'unins000.exe'
    if uninstaller.is_file():
        result['uninstall_exit_code']=subprocess.run([str(uninstaller),'/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART',
            '/LOG='+str(release/'uninstall-test.log')],cwd=ROOT,timeout=120).returncode
        result['success']=result['success'] and result['uninstall_exit_code']==0
    report_path.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result))
