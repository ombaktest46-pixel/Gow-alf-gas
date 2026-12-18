"""Build a reviewed extra WAD overlay on a local game dump.
Never edit installed assets. Only exact named payload copies of the known
SHA-pinned material records qualify. Explicit --wad approval is required.
"""
import argparse, json, os, struct, tempfile
from pathlib import Path
from audit53 import load, fingerprint

def source_seeds(folder, ns):
    seeds={}
    for p in sorted(folder.iterdir()):
        spec=ns['ABSOLUTE'].get(p.name.upper())
        if not spec or not p.is_file(): continue
        group, hashes, names=spec
        if ns['digest'](p) not in hashes: continue
        local={}
        with p.open('rb') as f:
            for _,typ,name,size,payload in ns['records'](f):
                if typ==0xd0001 and name in names:
                    data=payload[:size]
                    shift=4 if group=='HERO' else 5
                    ns['trim_material'](data,name,shift)
                    key=fingerprint(name,data)
                    local[key]=min(shift,local.get(key,shift))
        for key,shift in local.items():
            seeds[key]=min(shift,seeds.get(key,shift))
    return seeds

def repack(source,dest,seeds,ns):
    # Two passes: reject duplicate names before creating the overlay.
    import collections
    candidates={}
    seen=collections.Counter()
    with source.open('rb') as f:
        for _,typ,name,size,payload in ns['records'](f):
            if typ!=0xd0001: continue
            seen[name]+=1
            shift=seeds.get(fingerprint(name,payload[:size]))
            if shift: candidates[name]=shift
    candidates={n:s for n,s in candidates.items() if seen[n]==1}
    if not candidates: return 0
    with source.open('rb') as src, dest.open('wb') as out:
        for hdr,typ,name,size,payload in ns['records'](src):
            if typ==0xd0001 and name in candidates:
                data=ns['trim_material'](payload[:size],name,candidates[name])
                out.write(hdr[:4]+struct.pack('<I',len(data))+hdr[8:])
                out.write(data+bytes(-len(data)%16))
            else:
                out.write(hdr); out.write(payload)
    with source.open('rb') as src,dest.open('rb') as out:
        for a,b in zip(ns['records'](src),ns['records'](out),strict=True):
            if a[1]==0xd0001 and a[2] in candidates:
                data=ns['trim_material'](a[4][:a[3]],a[2],candidates[a[2]])
                assert b[0]==a[0][:4]+struct.pack('<I',len(data))+a[0][8:]
                assert b[4]==data+bytes(-len(data)%16)
            elif a!=b:
                raise ValueError('Non-target record changed')
    return len(candidates)

def build(game,out,approved,ns):
    game=game.resolve()
    out=out.resolve()
    if out==game or game in out.parents or out.exists():
        raise ValueError('Choose a new output folder outside game')
    prefix=Path('dvdroot_ps4/EXEC/WAD/PS4_LE') if (game/'dvdroot_ps4').is_dir() else Path('EXEC/WAD/PS4_LE')
    folder=game/prefix
    seeds=source_seeds(folder,ns)
    if not seeds: raise ValueError('No verified material seeds in this game version')
    report=[]
    # All or nothing: publish directory only after all approved WADs validate.
    out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        root=Path(tmp)/'overlay'; target=root/prefix
        target.mkdir(parents=True)
        for name in sorted(set(approved)):
            if Path(name).name!=name or not name.upper().endswith('.WAD'):
                raise ValueError('Invalid WAD basename')
            if name.upper() in ns['ABSOLUTE'] or name.upper() in ns['SPECS']:
                raise ValueError('Existing verified overlay; leave to built-in catalog')
            source=folder/name
            before=ns['digest'](source)
            dest=target/name
            count=repack(source,dest,seeds,ns)
            if not count: raise ValueError('No unique exact-match records in '+name)
            if ns['digest'](source)!=before: raise ValueError('Source changed')
            report.append(dict(wad=name,textures=count,source_sha256=before,
                output_sha256=ns['digest'](dest),bytes_saved=source.stat().st_size-dest.stat().st_size))
        os.rename(root,out)
    return report

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('game',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--wad',action='append',required=True)
    a=p.parse_args()
    print(json.dumps(build(a.game,a.output,a.wad,load()),indent=2))
