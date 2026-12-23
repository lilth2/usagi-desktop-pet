"""Single manifest for the current artwork; never searches legacy asset folders."""
import json
import sys
from pathlib import Path

BASE = Path(getattr(sys, '_MEIPASS', Path(__file__).resolve().parent))
ASSETS = BASE / 'resource' / 'runtime'


class AssetError(RuntimeError):
    pass


def read_manifest(folder=ASSETS):
    folder = Path(folder)
    try:
        manifest = json.loads((folder / 'manifest.json').read_text(encoding='utf-8'))
        assets = manifest['assets']
        if not assets:
            raise ValueError('素材清单为空')
        ids = set()
        for asset in assets:
            ident = asset['id']
            if not ident or ident in ids:
                raise ValueError('素材ID为空或重复')
            ids.add(ident)
            path = (folder / asset['file']).resolve()
            if not path.is_relative_to(folder.resolve()) or path.suffix.lower() != '.png':
                raise ValueError('素材文件必须为运行目录内的PNG')
            if asset['rule'] not in ('ordinary', 'late', 'sleep'):
                raise ValueError('未知时间外观分类')
        if manifest['default'] not in ids:
            raise ValueError('默认素材未列入清单')
        return manifest
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise AssetError(f'新角色素材清单无法读取：{folder / "manifest.json"}；{error}') from error


MANIFEST = read_manifest()
CHARACTER_ASSETS = tuple(MANIFEST['assets'])
DEFAULT_ASSET = MANIFEST['default']
ASSET_BY_ID = {asset['id']: asset for asset in CHARACTER_ASSETS}


def resource(kind, folder=None):
    folder = Path(folder) if folder is not None else ASSETS
    if kind not in ASSET_BY_ID:
        raise AssetError(f'新素材清单中没有角色ID：{kind}')
    path = folder / ASSET_BY_ID[kind]['file']
    if not path.is_file():
        raise AssetError(f'新角色素材缺失：{path}；请重新安装完整资源，不会回退到旧照片。')
    return path
