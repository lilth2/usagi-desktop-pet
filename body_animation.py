"""Local PNG atlas playback, layered underneath existing whole-pet motion."""
import json
import logging
import hashlib
from collections import OrderedDict
from PyQt5.QtGui import QPixmap
from theme import ASSETS
from character_assets import ASSET_BY_ID


class BodyAnimations:
    def __init__(self,folder=None):
        self.folder=folder or ASSETS/'animations'
        self.cache=OrderedDict()
        self.manifest={}
        self.warnings=[]
        try:
            self.manifest=json.loads((self.folder/'manifest.json').read_text(encoding='utf-8'))
        except (OSError,ValueError) as e:
            logging.warning('Body animation unavailable; static character remains usable: %s',e)
            self.warnings.append('新身体动画清单缺失或损坏，暂用整图动画。')
        for kind,clips in list(self.manifest.items()):
            try:
                expected=hashlib.sha256((ASSETS/ASSET_BY_ID[kind]['file']).read_bytes()).hexdigest()
                for clip,meta in list(clips.items()):
                    path=(self.folder/meta['file']).resolve()
                    if meta.get('source_sha256')!=expected or not path.is_relative_to(self.folder.resolve()):
                        del clips[clip]
                        self.warnings.append(f'{kind}/{clip}与新图不匹配，已停用该图集并保留整图动画。')
            except (OSError,KeyError,TypeError):
                del self.manifest[kind]
                self.warnings.append(f'{kind}身体动画来源无法核对，已停用该图集。')

    def metadata(self,kind,clip):
        return self.manifest.get(kind,{}).get(clip)

    def frame(self,kind,clip,elapsed):
        meta=self.metadata(kind,clip)
        if not meta:return None
        file=meta['file']
        if file not in self.cache:
            atlas=QPixmap(str(self.folder/file))
            if atlas.isNull():return None
            self.cache[file]=atlas
            while len(self.cache)>2:self.cache.popitem(last=False)
        self.cache.move_to_end(file)
        count=meta['count'];duration=meta['duration']
        progress=max(0,elapsed)/duration
        index=int(progress*count)%count if meta['loop'] else min(count-1,int(progress*count))
        size=meta['size'];columns=meta['columns']
        return self.cache[file].copy((index%columns)*size,(index//columns)*size,size,size)
