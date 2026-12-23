"""Build inventory and an actual-size alpha/body-animation inspection page."""
import hashlib
import html
import json
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];DOC=ROOT/'docs/resource-refresh'
manifest=json.loads((ROOT/'resource/runtime/manifest.json').read_text(encoding='utf-8'))
inventory=[];cards=[]
for a in manifest['assets']:
    original=ROOT/'resource/originals'/a['source']
    root_original=ROOT/a['source']
    digest=hashlib.sha256(original.read_bytes()).hexdigest()
    assert digest==a['source_sha256']==hashlib.sha256(root_original.read_bytes()).hexdigest()
    with Image.open(original) as raw:info={'filename':a['source'],'format':raw.format,'dimensions':list(raw.size),'alpha':False}
    with Image.open(ROOT/'resource/cutouts'/(a['id']+'.png')) as image:
        cutout={'format':image.format,'dimensions':list(image.size),'mode':image.mode,
                'alpha_range':list(image.getchannel('A').getextrema())}
    inventory.append({'id':a['id'],'label':a['label'],'rule':a['rule'],'original':info,
                      'original_unchanged':True,'transparent_output':cutout,'registration':a['registration'],
                      'included':True,'body_source_sha256':a['runtime_sha256']})
    ident=a['id'];static='../../resource/runtime/'+ident+'.png'
    cards.append(f'<article><h2>{html.escape(a["label"])}</h2><div class="stage"><img class="pet" src="{static}" alt="{ident}"></div><button data-id="{ident}" data-static="{static}">切换身体动画</button><p>{html.escape(a["source"])}<br>启动分类：{a["rule"]}</p><details><summary>边缘预览</summary><img class="edges" src="{ident}-edges.png" alt="三背景边缘检查"></details></article>')
(DOC/'inventory.json').write_text(json.dumps({'asset_version':'1.0.2','files':inventory,'duplicates':[],
    'excluded':[],'originals_bundled':False,'background_edit_authorized_by_latest_user_request':True,
    'extraction_method':'built-in image_gen background-extraction; generated alpha retained; proportional runtime registration only',
    'limitation':'图像工具抠图有边缘重采样，不宣称逐像素无损剪切；未要求改变表情或生成动作。'},ensure_ascii=False,indent=2),encoding='utf-8')
page='''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>1.02 新素材预览</title><style>body{font:15px system-ui;color:#59464d;background:#fffaf5;margin:24px}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(245px,1fr));gap:16px}article{border:1px solid #d5b5bf;border-radius:12px;padding:16px;min-width:0}h2{font-size:17px}.stage{height:150px;display:grid;place-items:center;background:repeating-conic-gradient(#ddd5db 0 25%,white 0 50%) 0/20px 20px}.stage.dark{background:#292a37}.stage.light{background:#fff9f2}.pet{width:110px;height:110px;object-fit:contain}.edges{width:100%;height:auto}button,select{margin-top:10px;padding:7px;border-radius:7px;border:1px solid #d5b5bf;background:#f6dce5;color:#59464d}p{overflow-wrap:anywhere;font-size:12px}</style><h1>吉伊卡哇 1.02 · 新素材</h1><p>下方为实际110逻辑像素素材大小；身体预览固定整图，只显示新图局部变形。全部图片按头宽统一，脚底/接触面y=280。原始照片保留。</p><label>背景 <select id="bg"><option value="">棋盘格</option><option value="dark">深色</option><option value="light">浅色</option></select></label><p><a href="runtime-pet-and-bubble.png">桌宠与气泡实拍</a> · <a href="runtime-menu.png">菜单实拍</a> · <a href="runtime-settings.png">设置实拍</a></p><main>'''+''.join(cards)+'''</main><script>document.querySelector('#bg').onchange=e=>document.querySelectorAll('.stage').forEach(s=>s.className='stage '+e.target.value);document.querySelectorAll('button[data-id]').forEach(b=>b.onclick=()=>{let img=b.parentNode.querySelector('.pet');let active=b.dataset.active!=='1';img.src=active?b.dataset.id+'-body.gif':b.dataset.static;img.style.width=active?'330px':'110px';img.style.maxWidth='100%';img.style.height='110px';b.dataset.active=active?'1':'0';b.textContent=active?'恢复静态原图':'切换身体动画';});</script></html>'''
(DOC/'index.html').write_text(page,encoding='utf-8')
print(DOC/'index.html')
