"""Bake new-art meshes only, reusing the existing continuous deformation math."""
import hashlib
import json
import math
from pathlib import Path
import numpy as np
from PIL import Image
from tools.author_body_animation import field, warp, backgrounds

ROOT = Path(__file__).resolve().parents[1]
RUNTIME = ROOT / 'resource/runtime'
SOURCES = ROOT / 'resource/animation_sources'
DOC = ROOT / 'docs/resource-refresh'


def region(name, center, radius, idle=.5, interact=1., happy=1., pivot=None, walk=None):
    r={'name':name,'center':center,'radius':radius,'idle':idle,'interact':interact,'happy':happy}
    if pivot is not None:r['pivot']=pivot
    if walk is not None:r['walk']=walk
    return r


# Coordinates are authored against the new normalized images, never copied
# from old rigs. Face and hat are fixed; no occluded part is reconstructed.
RIGS={
 'normal':{'face':[160,190,52,33], 'fixed_props':[[60,60,270,153]],
  'regions':[region('torso',[160,246],[34,19],.8,1.,1.3,walk=.5),
             region('arm-left',[104,231],[12,13],.05,1.4,2.,[118,223]),
             region('arm-right',[206,231],[12,13],.05,2.,2.,[199,221]),
             region('foot-left',[145,267],[9,9],0,0,0,walk=1.6),
             region('foot-right',[176,274],[8,7],0,0,0,walk=1.6)]},
 'office':{'face':[150,190,49,26], 'fixed_props':[[0,0,310,156],[0,182,107,285],[107,239,192,279]],
  'regions':[region('torso',[211,235],[16,20],.7,1.,1.),
             region('arm-right',[194,248],[11,9],.05,1.,1.3,[206,240])]},
 'desktop':{'face':[158,198,45,24], 'fixed_props':[[0,0,310,171],[82,222,215,283]],
  'regions':[region('torso',[218,239],[12,22],.7,1.,1.2),
             region('arm-right',[211,247],[10,9],.05,1.,1.2,[221,238])]},
 'happy':{'face':[160,190,49,28], 'fixed_props':[[0,0,310,157]],
  'regions':[region('torso',[160,242],[36,21],.8,1.1,1.4),
             region('arm-left',[99,225],[12,13],.05,1.8,2.8,[116,226]),
             region('arm-right',[222,225],[13,13],.05,2.8,2.8,[205,225])]},
 'late':{'face':[166,207,50,37], 'fixed_props':[[0,0,310,160],[107,210,155,248],[40,260,235,283]],
  'regions':[region('torso',[224,247],[18,19],.6,.8,.8)]},
 'late_scene':{'face':[213,184,18,26], 'fixed_props':[[0,0,310,158]],
  'regions':[region('torso',[155,232],[37,27],.7,.9,1.),region('tail',[137,267],[12,10],.2,.5,.5)]},
 'sleep':{'face':[150,230,49,24], 'fixed_props':[[0,0,310,190],[30,255,172,283]],
  'regions':[region('torso',[211,248],[24,16],.8,.8,.8)]},
}


def main():
    manifest=json.loads((RUNTIME/'manifest.json').read_text(encoding='utf-8'))
    atlas_dir=RUNTIME/'animations';atlas_dir.mkdir(exist_ok=True)
    DOC.mkdir(parents=True,exist_ok=True);metadata={}
    for item in manifest['assets']:
        kind=item['id'];image=Image.open(RUNTIME/item['file']).convert('RGBA')
        rig=RIGS[kind]
        rig.update(source='resource/runtime/'+item['file'],source_sha256=item['runtime_sha256'],
                   method='continuous local mesh; new-image coordinates',supplemented_body=False)
        source_dir=SOURCES/kind;source_dir.mkdir(parents=True,exist_ok=True)
        (source_dir/'rig.json').write_text(json.dumps(rig,ensure_ascii=False,indent=2),encoding='utf-8')
        clips=['idle'] if kind=='sleep' else ['idle','interact','happy']
        if kind=='normal':clips.append('walk')
        metadata[kind]={}
        for clip in clips:
            frames=[]
            for i in range(32):
                phase=2*math.pi*i/(31 if clip in ('interact','happy') else 32)
                dx,dy=field(rig,phase,clip)
                frames.append(warp(image,dx,dy))
            atlas=Image.new('RGBA',(2560,1280))
            for i,frame in enumerate(frames):atlas.paste(frame,(i%8*320,i//8*320))
            file=kind+'-'+clip+'.png';atlas.save(atlas_dir/file)
            metadata[kind][clip]={'file':file,'count':32,'columns':8,'size':320,
                                  'duration':6.0 if kind=='sleep' else 4.0 if clip=='idle' else 1.6,
                                  'loop':clip not in ('interact','happy'),
                                  'source_sha256':item['runtime_sha256']}
            if clip=='happy' or kind=='sleep':
                previews=[backgrounds(f) for f in frames]
                previews[0].save(DOC/(kind+'-body.gif'),save_all=True,append_images=previews[1:],
                                 duration=80 if kind!='sleep' else 180,loop=0,disposal=2)
        backgrounds(image).save(DOC/(kind+'-edges.png'))
        print('New-art atlas:',kind,','.join(clips),flush=True)
    (atlas_dir/'manifest.json').write_text(json.dumps(metadata,ensure_ascii=False,indent=2),encoding='utf-8')


if __name__=='__main__':
    main()
