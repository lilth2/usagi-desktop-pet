"""Update shipped guides without touching any user configuration."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
for name in ('使用说明.txt','使用说明.html'):
    path=ROOT/'packaging'/name
    text=path.read_text(encoding='utf-8')
    changes={
        '1.01（安装版本1.0.1）':'1.02（安装版本1.0.2）',
        'ChiikawaPet-Windows-Setup.exe':'ChiikawaPet-Windows-1.02-Setup.exe',
        'ChiikawaPet-macOS-arm64.dmg':'ChiikawaPet-macOS-arm64-1.02.dmg',
        'ChiikawaPet-macOS-x86_64.dmg':'ChiikawaPet-macOS-x86_64-1.02.dmg',
        '全部7张':'素材清单中的全部新图',
        '各版本已自带运行环境和素材':'已实际交付的安装包自带运行环境和素材',
        '帽子为独立透明配饰层，帽沿压在头顶及额头上沿，避开五官和道具。':
        '本版使用用户提供的戴帽新图；角色、帽子和道具一起构成透明素材，不再叠加旧帽子。身体图集只使用本版图片。',
    }
    for old,new in changes.items():text=text.replace(old,new)
    if '1.02新素材版' not in text:
        note='运行资源来自resource/runtime清单。原始JPG与旧图不打包；缺失新素材明确报错，不回退旧图。Mac 1.02构建与运行状态以实际交付报告为准。'
        if name.endswith('.txt'):text+='\n九、1.02新素材版\n'+note+'\n'
        else:text=text.replace('</main>','<section><h2>1.02新素材版</h2><p>'+note+'</p></section></main>')
    path.write_text(text,encoding='utf-8')
