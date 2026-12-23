import copy
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from character_assets import ASSETS, MANIFEST, AssetError, read_manifest, resource
from body_animation import BodyAnimations


class ResourceTests(unittest.TestCase):
    def test_runtime_and_animation_provenance_matches_new_images(self):
        player=BodyAnimations()
        self.assertFalse(player.warnings)
        for item in MANIFEST['assets']:
            digest=hashlib.sha256(resource(item['id']).read_bytes()).hexdigest()
            self.assertEqual(digest,item['runtime_sha256'])
            self.assertAlmostEqual(item['registration']['head_width'],140,places=3)
            for meta in player.manifest[item['id']].values():
                self.assertEqual(meta['source_sha256'],digest)

    def test_manifest_supports_one_two_and_more_than_seven_images(self):
        with tempfile.TemporaryDirectory() as temporary:
            folder=Path(temporary)
            for count in (1,2,8,13):
                data={'default':'pose0','assets':[{'id':f'pose{i}','file':f'pose{i}.png','rule':'ordinary'} for i in range(count)]}
                (folder/'manifest.json').write_text(json.dumps(data),encoding='utf-8')
                self.assertEqual(len(read_manifest(folder)['assets']),count)

    def test_missing_or_escaping_file_is_explicit_without_legacy_fallback(self):
        with tempfile.TemporaryDirectory() as temporary:
            folder=Path(temporary)
            with self.assertRaisesRegex(AssetError,'不会回退到旧照片'):
                resource(MANIFEST['default'],folder)
            data=copy.deepcopy(MANIFEST);data['assets'][0]['file']='../old.png'
            (folder/'manifest.json').write_text(json.dumps(data),encoding='utf-8')
            with self.assertRaises(AssetError):read_manifest(folder)

    def test_old_body_atlas_metadata_is_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            folder=Path(temporary)
            (folder/'manifest.json').write_text(json.dumps({'normal':{'idle':{
                'file':'old.png','count':32,'columns':8,'size':320,'duration':4,'loop':True,
                'source_sha256':'old-photo-digest'}}}),encoding='utf-8')
            player=BodyAnimations(folder)
            self.assertIsNone(player.frame('normal','idle',1))
            self.assertTrue(player.warnings)


if __name__=='__main__':unittest.main()
