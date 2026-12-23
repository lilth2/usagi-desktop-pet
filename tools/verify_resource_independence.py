"""Prove the one-file build runs while the source resource directory is absent."""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
source=(ROOT/'resource').resolve()
hidden=(ROOT/'.resource-hidden-1.02-check').resolve()
assert source.is_relative_to(ROOT.resolve()) and hidden.is_relative_to(ROOT.resolve())
assert source.is_dir() and not hidden.exists()
output=ROOT/'docs/resource-refresh/independent-app-check.json'
report={'success':False,'source_resource_unavailable_during_test':True,'working_directory_outside_project':True}
with tempfile.TemporaryDirectory(prefix='ChiikawaStandalone-') as temporary:
    folder=Path(temporary)
    exe=folder/'ChiikawaPet.exe'
    shutil.copy2(ROOT/'deliverables/1.02-new-art/bin/ChiikawaPet.exe',exe)
    source.rename(hidden)
    try:
        run=subprocess.run([sys.executable,str(ROOT/'packaging/run_package_check.py'),str(exe),str(output)],cwd=folder,timeout=140)
        check=json.loads(output.read_text(encoding='utf-8'))
        assert run.returncode==0 and check['success'] and check['new_assets_only']
        assert check['asset_version']=='1.0.2'
        report['success']=True
        report['exit_code']=run.returncode
    finally:
        hidden.rename(source)
        report['source_resource_restored']=source.is_dir()
        (ROOT/'docs/resource-refresh/independence-result.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(report))
