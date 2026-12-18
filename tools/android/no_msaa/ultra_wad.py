# Appended to the isolated test payload's alf_fx.py. Never edit installed WADs.
_base_layers = extend_layers
ULTRA = {'CRN050.WAD': ('WORLD',
                {'03f47260baafa82a1a1db2f2f51ca37aef80fdfa6df42d289ae902f4e61d9d80': 'cc9435ebe839ab9b780fbcfd1301991f5956169af70f9fdd5f83a87478fa55aa'},
                ['TXECA2B4C9.19E3864E.dds',
                 'TXE87CC3AE.091CE0D0.dds',
                 'TX8974FDAE.4EF0B1DA.dds',
                 'TX7A0E4A2D.CF54636E.dds',
                 'TX1710BEE2.0540E381.dds',
                 'TXC0209331.FB92274C.dds']),
 'GAZ100.WAD': ('WORLD',
                {'80ad823fd04bc45fe013bcd046fe136cb8c86abf3965587fb0bdf2f12da50678': '5c76d06d48c572b5feccda38586d3e2f33477f77aaa29b8a94891aa48f3f7532'},
                ['TXFAC52125.D4E8B371.dds',
                 'TXDEF8C82E.9F8F6838.dds',
                 'TXD62E177C.0CBAA4E4.dds',
                 'TX82E1D5AE.6B5A300D.dds',
                 'TXC8CB8A96.49998467.dds',
                 'TX9D7AF9E3.EA414142.dds',
                 'TX64561DA5.EF2B4CEB.dds',
                 'TX5E9BE7BD.CF4F6486.dds']),
 'OLY100.WAD': ('WORLD',
                {'599a4186a838aa78e581ad191dce4fad827c281a7f56996ed09212c7f4d7f60d': '1e17c5408895c7a86bcd64d06371e28c6dba578d1ca0d2b0af891698bdffa9e1',
                 '9d09834e32178eccc4ceaf45727aaa2705f3e06bb196377e6567f940e7bbdd53': '8cdaa692f9e164f546cc994d4cd0ed996866bbdeb3c7d119c504b72118659420'},
                ['TXED050A9A.6391CC4B.dds',
                 'TXDEF8C82E.9F8F6838.dds',
                 'TX82FE1AE7.FCB99DD7.dds',
                 'TX4A8160F8.AC579874.dds',
                 'TX0BC2D254.497C3D1A.dds',
                 'TXCF351935.44C63B6C.dds',
                 'TXC8CB8A96.49998467.dds',
                 'TXC02A4A5F.D592FA0A.dds',
                 'TXBDBD5F8A.5080870D.dds',
                 'TX64561DA5.EF2B4CEB.dds',
                 'TX5E9BE7BD.CF4F6486.dds']),
 'OLYTITAN1.WAD': ('TITAN',
                   {'cbad6c29c93fc86656021fb710e1a9a185a3269ddbc2d04357fe3772f2e8eaaf': '1ff348feb1799fccd0f438f281209885d147a9bd4bfb82b48cbb4d7162eec79d'},
                   ['TXF90A2F22.DF685580.dds',
                    'TXA82CA3BE.6969B9BD.dds',
                    'TX916A8B7B.9B8599DA.dds',
                    'TX63A19B61.BA8A6E68.dds',
                    'TX519EB276.D2241D76.dds']),
 'R_POSEIDON00.WAD': ('BOSS',
                      {'eaea94605519f329846f586f1a82951f801d20f0d617e57dc84d77b68fefa336': '68e7d340ef74be1530c316b1d87db6554089936fff598fb231e06819217945f6'},
                      ['TXCE03C521.2E1834C7.dds',
                       'TXC3E36968.EF5650F5.dds',
                       'TXC05B026D.85CE77FF.dds',
                       'TXC02FB935.A8F371F0.dds',
                       'TXB6857B50.6E0146FF.dds',
                       'TX5407C274.16DFD404.dds',
                       'TX2A5D014D.225989E1.dds']),
 'R_POSMAIN00.WAD': ('BOSS',
                     {'1f1ae6957aaee7406b87b912bda232970b611c167c5f3972f57baa72cd9b0709': '4fe925ae57fa1257f4a1de442fa7d155587ff52bdeab8d35d4d8da75e02fb862'},
                     ['TX4CC11E1C.45D9B667.dds',
                      'TX02942235.B6900F21.dds',
                      'TXD15B943C.302D323A.dds',
                      'TX767F03A7.7D962B19.dds',
                      'TX5D63928B.9F375064.dds',
                      'TX45B31743.F5D04965.dds',
                      'TX3BE77B2C.4CA3480C.dds',
                      'TX06575AB9.6EC7A89F.dds']),
 'TITANFIGHT.WAD': ('TITAN',
                    {'7e4611182009d49d11601b8bf613999dae4ca42113a713ae1ddee1573c35f2e9': 'f22743cc80d9699ca44dc210d240bbfe0cef9c7f7db97e9bdebb685b83b763b2'},
                    ['TX9ACE0393.589638EE.dds'])}

def trim_material(data, name):
    # LE texture record, DDS header and BC1 levels in descending size.
    if (len(data) < 204 or data[:4] != b'\x07\x00\x01\x00'
            or data[4:60].split(b'\0',1)[0] != name.encode('ascii')
            or data[76:84] != b'DDS |\0\0\0' or data[160:164] != b'DXT1'
            or struct.unpack_from('<I', data, 188)[0]):
        raise ValueError('Expected a named BC1 2D texture')
    h,w,linear,depth,count = struct.unpack_from('<5I', data, 88)
    if w != h or w not in (1024,2048) or linear or depth or count != w.bit_length()-1:
        raise ValueError('Unexpected DDS geometry')
    sizes = [((max(1,w >> i)+3)//4)**2*8 for i in range(count)]
    if len(data) != 204 + sum(sizes):
        raise ValueError('Invalid BC1 mip chain')
    header = bytearray(data[:204])
    struct.pack_into('<II',header,88,h>>4,w>>4)
    struct.pack_into('<I',header,104,count-4)
    return bytes(header) + data[204+sum(sizes[:4]):]

def repack_materials(source, dest, names):
    todo = set(names)
    with open(source,'rb') as src, open(dest,'wb') as out:
        for header,kind,name,size,payload in records(src):
            if kind==0xd0001 and name in names:
                if name not in todo:
                    raise ValueError('Duplicate texture')
                todo.remove(name)
                payload = trim_material(payload[:size],name)
                header = header[:4]+struct.pack('<I',len(payload))+header[8:]
                payload += bytes(-len(payload)%16)
            out.write(header)
            out.write(payload)
    if todo:
        raise ValueError('Missing material')

def extend_layers(game,out,layers,*,child,mod_files,game_path):
    result = _base_layers(game,out,layers,child=child,mod_files=mod_files,game_path=game_path)
    targets = {k:v for k,v in ULTRA.items() if os.getenv('ALF4_'+v[0])=='1'}
    if not targets:
        return result
    flat = not child(game,'dvdroot_ps4').is_dir()
    prefix = Path('EXEC/WAD/PS4_LE') if flat else Path('dvdroot_ps4/EXEC/WAD/PS4_LE')
    overrides = {}
    for _,layer in result:
        for rel,path in mod_files(layer,game):
            overrides[game_path(rel,flat).as_posix().casefold()] = path
    result = list(result)
    for name,(group,hashes,names) in targets.items():
        rel = prefix/name
        try:
            source = overrides.get(rel.as_posix().casefold())
            if source is None:
                source = game
                for part in rel.parts:
                    source = child(source,part)
            key = digest(source)
            if key not in hashes:
                raise ValueError('Unrecognized WAD digest')
            expected = hashes[key]
            root = Path(out)/'alf-material-v1'/expected
            dest = root/rel
            dest.parent.mkdir(parents=True,exist_ok=True)
            if not dest.is_file() or digest(dest)!=expected:
                with tempfile.NamedTemporaryFile(dir=dest.parent, delete=False) as tmp:
                    temp=Path(tmp.name)
                try:
                    repack_materials(source,temp,names)
                    if digest(temp)!=expected:
                        raise ValueError('Output SHA256 mismatch')
                    os.replace(temp,dest)
                finally:
                    temp.unlink(missing_ok=True)
            result.append(('ALF4_'+group+'_'+name,root))
            print(f'ALF_EXP4_WAD verified={name} textures={len(names)} saved={source.stat().st_size-dest.stat().st_size}',file=sys.stderr)
        except (OSError, ValueError, struct.error) as error:
            print(f'ALF_EXP4_WAD skipped={name} reason={error}',file=sys.stderr)
    return result
