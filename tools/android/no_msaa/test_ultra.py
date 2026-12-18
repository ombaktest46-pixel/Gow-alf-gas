"""Synthetic CI tests and an optional read-only local WAD audit."""
import os, struct, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch

here=Path(__file__).resolve().parent
fx=(here.parent/'aot-baseline'/'alf_fx.py').read_text()
lab=(here/'ultra_wad.py').read_text()
ns={}
exec(fx+'\n'+lab,ns)
targets=ns['ULTRA']

class Materials(unittest.TestCase):
    def test_global_audit(self):
        import audit53
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d)
            data=bytearray(204)
            data[:6]=b'\x07\0\x01\0TX'
            data[76:84]=b'DDS |\0\0\0'
            data[160:164]=b'DXT1'
            side=512
            levels=side.bit_length()-1
            struct.pack_into('<5I',data,88,side,side,0,0,levels)
            content=bytes(data)+b''.join(bytes((((side>>i)+3)//4)**2*8) for i in range(levels))
            def rec(payload):
                return struct.pack('<II',0xd0001,len(payload))+b'TX'+bytes(54)+payload+bytes(-len(payload)%16)
            source=folder/'KNOWN.WAD'
            source.write_bytes(rec(content))
            (folder/'NEW.WAD').write_bytes(rec(content))
            (folder/'CHANGED.WAD').write_bytes(rec(content[:-1]+b'X'))
            (folder/'DUP.WAD').write_bytes(rec(content)*2)
            (folder/'BAD.WAD').write_bytes(b'x')
            context=dict(ns)
            context['ABSOLUTE']={'KNOWN.WAD':('WORLD',{ns['digest'](source):'unused'},['TX'])}
            report=audit53.audit(folder,context)
            self.assertEqual(report['inventory'],5)
            self.assertEqual(report['candidate_wads'],2)
            self.assertEqual(report['candidate_textures'],2)
            self.assertIn('BAD.WAD',report['errors'])
            self.assertEqual(report['scene_coverage'],'unverified')

    def test_exp57_repack(self):
        import expand57
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d)
            data=bytearray(204)
            data[:6]=b'\x07\0\x01\0TX'
            data[76:84]=b'DDS |\0\0\0'
            data[160:164]=b'DXT1'
            struct.pack_into('<5I',data,88,512,512,0,0,9)
            content=bytes(data)+b''.join(bytes((((512>>i)+3)//4)**2*8) for i in range(9))
            def rec(kind,name,payload):
                return struct.pack('<II',kind,len(payload))+name.encode()+bytes(56-len(name))+payload+bytes(-len(payload)%16)
            other=rec(1,'SCRIPT',b'keep this unchanged')
            source=folder/'source.wad'; dest=folder/'dest.wad'
            source.write_bytes(rec(0xd0001,'TX',content)+other)
            seeds={expand57.fingerprint('TX',content):5}
            self.assertEqual(expand57.repack(source,dest,seeds,ns),1)
            self.assertLess(dest.stat().st_size,source.stat().st_size)
            self.assertTrue(dest.read_bytes().endswith(other))
            source.write_bytes(rec(0xd0001,'TX',content)*2)
            self.assertEqual(expand57.repack(source,folder/'duplicate.wad',seeds,ns),0)
            source.write_bytes(rec(0xd0001,'TX',content[:-1]+b'X'))
            self.assertEqual(expand57.repack(source,folder/'changed.wad',seeds,ns),0)

    def test_off(self):
        layers=[]
        with patch.dict(os.environ,{},clear=True):
            self.assertIs(ns['extend_layers'](None,None,layers,child=None,mod_files=None,game_path=None),layers)

    def test_dimensions(self):
        for side in [512,1024,2048]:
            d=bytearray(204)
            d[:6]=b'\x07\0\x01\0TX'
            d[76:84]=b'DDS |\0\0\0'
            d[160:164]=b'DXT1'
            levels=side.bit_length()-1
            struct.pack_into('<5I',d,88,side,side,0,0,levels)
            tail=[bytes([i])*(((side>>i)+3)//4)**2*8 for i in range(levels)]
            data=bytes(d)+b''.join(tail)
            trimmed=ns['trim_material'](data,'TX')
            self.assertEqual(trimmed[204:],b''.join(tail[4:]))
            self.assertEqual(struct.unpack_from('<5I',trimmed,88),(side>>4,side>>4,0,0,levels-4))
            lower=ns['trim_material'](data,'TX',5)
            self.assertEqual(lower[204:],b''.join(tail[5:]))
            self.assertEqual(struct.unpack_from('<5I',lower,88),(side>>5,side>>5,0,0,levels-5))
            for bad in [data[:-1],data+b'X',data[:160]+b'DXT5'+data[164:]]:
                with self.assertRaises(ValueError): ns['trim_material'](bad,'TX')

    def test_unrecognized(self):
        with tempfile.TemporaryDirectory() as d, patch.dict(os.environ,{'ALF4_BOSS':'1'},clear=True):
            folder=Path(d)/'EXEC/WAD/PS4_LE'
            folder.mkdir(parents=True)
            for name in targets: (folder/name).write_bytes(b'unknown')
            self.assertFalse(ns['extend_layers'](Path(d),Path(d),[],child=lambda p,n:p/n,mod_files=None,game_path=None))

    @unittest.skipUnless(os.getenv('ALF4_GAME'),'local WAD test requires the game directory')
    def test_absolute_assets(self):
        sys.path.insert(0,os.environ['ALF4_MODS'])
        import mods
        game=Path(os.environ['ALF4_GAME'])
        prefix=Path('EXEC/WAD/PS4_LE')
        groups={v[0] for v in ns['ABSOLUTE'].values()}
        flags={'ALF4_'+k:'1' for k in groups}
        flags.update(ALF5_ABSOLUTE='1',GOW3_ALF_COMBAT_FX='1',GOW3_ALF_AMBIENT_FX='1')
        with tempfile.TemporaryDirectory() as d, patch.dict(os.environ,flags,clear=True):
            layers=ns['extend_layers'](game,Path(d),[],child=mods.child,mod_files=mods.mod_files,game_path=mods.game_path)
            root=mods.build_overlay(game,Path(d),layers)
            self.assertEqual(sum(k.startswith('ALF4_') for k,_ in layers),len(ns['ABSOLUTE']))
            saved=changed=0
            for name,(role,hashes,names) in ns['ABSOLUTE'].items():
                source=game/prefix/name
                if name=='OLY100.WAD':
                    self.assertFalse(any(k=='ALF FX '+name for k,_ in layers))
                    source=Path(d)/'alf-fx-v1'/(name+'-'+ns['digest'](source))/prefix/name
                target=root/prefix/name
                key=ns['digest'](source)
                self.assertEqual(ns['digest'](target),hashes[key])
                with source.open('rb') as a,target.open('rb') as b:
                    for x,y in zip(ns['records'](a),ns['records'](b),strict=True):
                        if x[1]==0xd0001 and x[2] in names:
                            shift=4 if role=='HERO' else 5
                            self.assertEqual(ns['trim_material'](x[4][:x[3]],x[2],shift),y[4][:y[3]])
                            self.assertEqual(x[2],y[2])
                            changed+=1
                            saved+=x[3]-y[3]
                        else: self.assertEqual(x,y)
            print('ABSOLUTE',changed,saved)
            self.assertEqual(changed,461)
            weapon='R_W_EXPLOSIVE5.WAD'
            self.assertEqual(ns['digest'](root/prefix/weapon),
                ns['SPECS'][weapon][1][ns['digest'](game/prefix/weapon)])
    @unittest.skipUnless(os.getenv('ALF4_GAME'),'local WAD test requires the game directory')
    def test_local_assets(self):
        sys.path.insert(0,os.environ['ALF4_MODS'])
        import mods
        game=Path(os.environ['ALF4_GAME'])
        prefix=Path('EXEC/WAD/PS4_LE')
        for group in ('BOSS','TITAN','WORLD','STACK'):
            flags={'ALF4_'+group:'1'} if group!='STACK' else dict(ALF4_WORLD='1',GOW3_ALF_AMBIENT_FX='1')
            with tempfile.TemporaryDirectory() as d, patch.dict(os.environ,flags,clear=True):
                def mount():
                    return ns['extend_layers'](game,Path(d),[],child=mods.child,mod_files=mods.mod_files,game_path=mods.game_path)
                layers=mount()
                root=mods.build_overlay(game,Path(d),layers)
                expected={'BOSS':2,'TITAN':2,'WORLD':3,'STACK':3}[group]
                self.assertEqual(sum(k.startswith('ALF4_') for k,_ in layers),expected)
                saved=changed=0
                for name,(role,hashes,names) in targets.items():
                    if 'ALF4_'+role not in flags: continue
                    source=game/prefix/name
                    if group=='STACK' and name=='OLY100.WAD':
                        self.assertFalse(any(k=='ALF FX '+name for k,_ in layers))
                        source=Path(d)/'alf-fx-v1'/(name+'-'+ns['digest'](source))/prefix/name
                    target=root/prefix/name
                    key=ns['digest'](source)
                    self.assertEqual(ns['digest'](target),hashes[key])
                    saved+=source.stat().st_size-target.stat().st_size
                    with source.open('rb') as a,target.open('rb') as b:
                        for x,y in zip(ns['records'](a),ns['records'](b),strict=True):
                            if x[1]==0xd0001 and x[2] in names:
                                self.assertEqual(x[2],y[2])
                                self.assertEqual(ns['trim_material'](x[4][:x[3]],x[2]),y[4][:y[3]])
                                changed+=1
                            else:
                                self.assertTrue(x==y)
                    self.assertEqual(ns['digest'](source),key)
                with patch.dict(ns,{'repack_materials':lambda *a:self.fail('cache miss')}):
                    self.assertEqual(mount(),layers)
                print(group,changed,saved)

if __name__=='__main__': unittest.main()
