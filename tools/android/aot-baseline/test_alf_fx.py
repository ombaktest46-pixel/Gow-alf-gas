"""Synthetic regression tests; proprietary WADs not distributed."""
import io
import os
from pathlib import Path
import struct
import tarfile
import tempfile
import unittest
from unittest.mock import patch
import alf_fx
import stage

def record(typ, name, payload=b'', size=None):
    return (struct.pack('<II', typ, len(payload) if size is None else size)
            + name.encode().ljust(56,b'\0') + payload + bytes((-len(payload)) & 15))

class FxTests(unittest.TestCase):
    def test_rewrite(self):
        d = bytearray(204)
        d[76:80] = b'DDS '
        d[160:164] = b'DXT5'
        struct.pack_into('<II',d,88,32,32)
        struct.pack_into('<I',d,104,2)
        d += bytes([123]) * ((8*8+4*4)*16)
        original = record(2,'GroupStart') + record(0,'EntityCount',size=7)
        original += record(0xd0001,'FX.dds',d) + record(1,'unrelated',b'abc') + record(3,'GroupEnd')
        with tempfile.TemporaryDirectory() as t:
            a,b = Path(t)/'in',Path(t)/'out'
            a.write_bytes(original)
            alf_fx.rewrite(a,b,{'FX.dds'})
            assert a.read_bytes() == original
            before=list(alf_fx.records(io.BytesIO(original)))
            after=list(alf_fx.records(io.BytesIO(b.read_bytes())))
            self.assertEqual(before[:2]+before[3:],after[:2]+after[3:])
            self.assertEqual(struct.unpack_from('<II',after[2][4],88),(16,16))
            self.assertEqual(struct.unpack_from('<I',after[2][4],104)[0],1)
            self.assertEqual(after[2][4][204:after[2][3]],bytes(256))
    def test_off_does_not_scan(self):
        with patch.dict(os.environ,{'GOW3_ALF_COMBAT_FX':'0','GOW3_ALF_AMBIENT_FX':'0'}):
            layers=[('base',Path('test'))]
            self.assertIs(alf_fx.extend_layers(None,None,layers,child=None,mod_files=None,game_path=None),layers)
    def test_payload_exact_changes(self):
        raw=io.BytesIO()
        old={'gow3port/scripts/mods.py':b'def build_overlay(game, out, layers):\n    owners = {}\n    overlay = game\n    if layers:\n        return overlay\n    return game\ndef main():\n    print(build_overlay(args.game, args.out, layers))\n',
             'gow3port/arm64/lib/libbbrecomp.so':b'original compiler'}
        with tarfile.open(fileobj=raw,mode='w:gz') as t:
            for n,b in old.items():
                info=tarfile.TarInfo(n);info.size=len(b);t.addfile(info,io.BytesIO(b))
        data={'assets/runtime.payload':raw.getvalue(),'assets/runtime.mali.payload':b'mali'}
        stage.patched_fx(data,b'# test script\n')
        with tarfile.open(fileobj=io.BytesIO(data['assets/runtime.payload']),mode='r:gz') as t:
            self.assertEqual(t.extractfile('gow3port/arm64/lib/libbbrecomp.so').read(),old['gow3port/arm64/lib/libbbrecomp.so'])
            loader=t.extractfile('gow3port/scripts/mods.py').read()
            self.assertIn(b'from alf_fx import extend_layers',loader)
            self.assertIn(b'ALF_WAD_MOUNT count=',loader)
            compile(loader,'mods.py','exec')
            self.assertEqual(t.extractfile('gow3port/scripts/alf_fx.py').read(),b'# test script\n')
        self.assertEqual(data['assets/runtime.mali.payload'],b'mali')
        self.assertEqual(data['assets/runtime.sha256'].decode().strip(),stage.sha(data['assets/runtime.payload']))

if __name__=='__main__':
    unittest.main()
