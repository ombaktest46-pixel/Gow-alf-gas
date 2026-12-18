"""Read-only whole-game WAD audit; exact verified texture copies are candidates only."""
import argparse, hashlib, json, collections
from pathlib import Path
HERE=Path(__file__).resolve().parent
def load():
    ns={}
    exec((HERE.parent/'aot-baseline'/'alf_fx.py').read_text()+'\n'+
         (HERE/'ultra_wad.py').read_text(), ns)
    return ns
def fingerprint(name,payload):
    return name,hashlib.sha256(payload).hexdigest()
def audit(folder, ns):
    files=sorted(p for p in folder.iterdir() if p.is_file() and p.suffix.casefold()=='.wad')
    seeds={}
    errors={}
    known=ns['ABSOLUTE']
    for p in files:
        spec=known.get(p.name.upper())
        if not spec: continue
        role,hashes,names=spec
        try:
            if ns['digest'](p) not in hashes: continue
            local={}
            with p.open('rb') as f:
                for _,typ,name,size,payload in ns['records'](f):
                    if typ==0xd0001 and name in names:
                        data=payload[:size]
                        ns['trim_material'](data,name,4 if role=='HERO' else 5)
                        local[fingerprint(name,data)]=role
            for key,role in local.items(): seeds.setdefault(key,set()).add(role)
        except (OSError,ValueError,UnicodeError) as e:
            errors[p.name]=str(e)
    report=[]
    for p in files:
        seen=collections.Counter()
        matches={}
        total=0
        try:
            with p.open('rb') as f:
                for _,typ,name,size,payload in ns['records'](f):
                    if typ!=0xd0001: continue
                    total+=1
                    seen[name]+=1
                    roles=seeds.get(fingerprint(name,payload[:size]))
                    if roles: matches[name]=sorted(roles)
            matches={n:v for n,v in matches.items() if seen[n]==1}
            report.append(dict(wad=p.name, sha256=ns['digest'](p) if matches else None,
                textures=total, exact_verified_texture_candidates=matches,
                known_catalog=p.name.upper() in known))
        except (OSError,ValueError,UnicodeError) as e:
            errors[p.name]=str(e)
    return dict(inventory=len(files), parsed=len(report), seed_records=len(seeds),
        candidate_wads=sum(bool(x['exact_verified_texture_candidates']) for x in report),
        candidate_textures=sum(len(x['exact_verified_texture_candidates']) for x in report),
        errors=errors, scene_coverage='unverified', assets=report)
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    args=parser.parse_args()
    base=args.game/'dvdroot_ps4' if (args.game/'dvdroot_ps4').is_dir() else args.game
    print(json.dumps(audit(base/'EXEC/WAD/PS4_LE',load()),indent=2))
