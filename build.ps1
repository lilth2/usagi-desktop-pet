$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
& '.\.venv\Scripts\python.exe' -m PyInstaller --noconfirm --clean --onefile --windowed --name ChiikawaPet --distpath 'deliverables/1.02-new-art/bin' --workpath 'build/1.02-new-art' --icon 'resource/runtime/icon.ico' --add-data 'resource/runtime;resource/runtime' desktop_pet.py
if ($LASTEXITCODE -ne 0) { throw 'ChiikawaPet build failed' }
