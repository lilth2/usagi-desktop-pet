#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
if [ "$(uname -s)" != Darwin ]; then
  echo '请在苹果电脑上运行。'; exit 1
fi
if ! command -v python3 >/dev/null; then
  echo '需要先安装 Python 3（建议3.12），再双击此文件。'
  echo '官方下载：https://www.python.org/downloads/macos/'
  read -r -p '按回车关闭…'; exit 1
fi
echo '本机生成安装包，不上传项目到GitHub。首次会从PyPI下载构建依赖。'
python3 -m venv .mac-build-venv
source .mac-build-venv/bin/activate
python -m pip install -r requirements.txt PyInstaller==6.22.3
arch="$(python -c 'import platform; print(platform.machine())')"
export MACOSX_DEPLOYMENT_TARGET=11.0
bash packaging/build_macos.sh "$arch"
open deliverables
echo '完成。DMG和使用说明在deliverables目录中。'
read -r -p '按回车关闭…'
