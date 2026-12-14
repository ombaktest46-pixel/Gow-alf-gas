"""Opt-in visual FX texture replacement for exact, user-owned WAD versions.
Does not remove particles, meshes, emitters, scripts, hitboxes or draw calls.
"""
import hashlib
import os
from pathlib import Path
import struct
import sys
import tempfile

SPECS = {
    'R_W_EXPLOSIVE0.WAD': ('GOW3_ALF_COMBAT_FX', {
        'dc15508867ede3d9b8ee1efeb97b5127e723fa35bc24483d18dba1fedd624cf5':
        'e2fce1a03cc3fbac6112e3405fbd85d81ffb68aa869168766a814e194ffa9ac2',
        '6cf253aa739324a2f3aa7ad99adbc157461a93ba7424a21a7d36d90fc1e36138':
        'a70e203883927f8865bc4772593447194eeb106a27fb797404076ef472c5ec69',
    }, {'TXAD911178.0F158C78.dds', 'TX6E5ABE43.981AF17A.dds'}),
    'OLY100.WAD': ('GOW3_ALF_AMBIENT_FX', {
        '599a4186a838aa78e581ad191dce4fad827c281a7f56996ed09212c7f4d7f60d':
        '9d09834e32178eccc4ceaf45727aaa2705f3e06bb196377e6567f940e7bbdd53',
        'a97fa8cb2b33f061896179e4080af07eab73a3a0911bf207818530e0ab972346':
        '8f5d5d2c9c69cc35a6dcf5841016efc44ec1626a556dc227b219b0aa12ff825a',
    }, {'TX7586AA3F.BC910171.dds', 'TX2CF3AC3F.0772F028.dds'}),
}


def digest(path):
    h = hashlib.sha256()
    with open(path, 'rb') as src:
        for chunk in iter(lambda: src.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def records(src):
    depth = 0
    while True:
        hdr = src.read(64)
        if not hdr:
            break
        if len(hdr) != 64:
            raise ValueError('Truncated WAD header')
        typ, size = struct.unpack_from('<II', hdr)
        name = hdr[8:].split(b'\0', 1)[0].decode('ascii')
        if typ == 0 and name == 'EntityCount':
            size = 0
        if size > 64 * 1024 * 1024:
            raise ValueError('Unexpected WAD entry size')
        padded = (size + 15) & ~15
        payload = src.read(padded)
        if len(payload) != padded:
            raise ValueError('Truncated WAD entry')
        if typ == 2:
            depth += 1
        elif typ == 3:
            depth -= 1
            if depth < 0:
                raise ValueError('Unbalanced WAD groups')
        yield hdr, typ, name, size, payload
    if depth:
        raise ValueError('Unbalanced WAD groups')


def mute_dds(payload):
    d = bytearray(payload[:204])
    if (len(d) != 204 or d[76:80] != b'DDS ' or d[160:164] != b'DXT5'
            or struct.unpack_from('<I', d, 188)[0] != 0):
        raise ValueError('Expected 2D DXT5 DDS')
    h, w = struct.unpack_from('<II', d, 88)
    count = struct.unpack_from('<I', d, 104)[0]
    if not (1 <= w <= 2048 and 1 <= h <= 2048 and 1 <= count <= 12):
        raise ValueError('Unexpected DDS dimensions')
    dims = [(max(1,w >> j), max(1,h >> j)) for j in range(count)]
    sizes = [((x+3)//4)*((y+3)//4)*16 for x,y in dims]
    if len(payload) != 204 + sum(sizes):
        raise ValueError('DDS mip length mismatch')
    level = next(j for j,(x,y) in enumerate(dims) if max(x,y) <= 16)
    w,h = dims[level]
    struct.pack_into('<II', d, 88, h, w)
    struct.pack_into('<I', d, 104, count-level)
    return bytes(d) + bytes(sum(sizes[level:]))


def rewrite(source, dest, names):
    changed = set()
    with open(source, 'rb') as src, open(dest, 'wb') as out:
        for hdr, typ, name, size, payload in records(src):
            if typ == 0xd0001 and name in names:
                if name in changed:
                    raise ValueError('Duplicate target texture')
                content = mute_dds(payload[:size])
                h = bytearray(hdr)
                struct.pack_into('<I', h, 4, len(content))
                out.write(h)
                out.write(content)
                out.write(bytes((-len(content)) & 15))
                changed.add(name)
            else:
                out.write(hdr)
                out.write(payload)
    if changed != names:
        raise ValueError('Missing target texture')
    with open(dest, 'rb') as f:
        found = {name for _,typ,name,_,_ in records(f) if typ == 0xd0001 and name in names}
    if found != names:
        raise ValueError('Output validation failed')


def extend_layers(game, out, layers, *, child, mod_files, game_path):
    enabled = {name: spec for name,spec in SPECS.items() if os.environ.get(spec[0]) == '1'}
    if not enabled:
        return layers
    flat = not child(game, 'dvdroot_ps4').is_dir()
    prefix = Path('EXEC/WAD/PS4_LE') if flat else Path('dvdroot_ps4/EXEC/WAD/PS4_LE')
    sources = {}
    for name in enabled:
        path = game
        for part in (prefix / name).parts:
            path = child(path, part)
        sources[(prefix / name).as_posix().casefold()] = path
    for _, layer in layers:
        for relative, source in mod_files(layer, game):
            key = game_path(relative, flat).as_posix().casefold()
            if key in sources:
                sources[key] = source
    result = list(layers)
    for name, (_, hashes, names) in enabled.items():
        relative = prefix / name
        source = sources[relative.as_posix().casefold()]
        try:
            key = digest(source)
            if key not in hashes:
                print(f'ALF_FX skip {name}: unrecognized archive SHA256 {key}', file=sys.stderr)
                continue
            expected = hashes[key]
            root = Path(out) / 'alf-fx-v1' / (name + '-' + key)
            dest = root / relative
            dest.parent.mkdir(parents=True, exist_ok=True)
            if not (dest.is_file() and digest(dest) == expected):
                with tempfile.NamedTemporaryFile(dir=dest.parent, delete=False) as tmp:
                    temp = Path(tmp.name)
                try:
                    rewrite(source, temp, names)
                    if digest(temp) != expected:
                        raise ValueError('Repacked archive failed expected SHA256')
                    os.replace(temp, dest)
                finally:
                    temp.unlink(missing_ok=True)
            result.append(('ALF FX ' + name, root))
            print(f'ALF_FX {name}: {len(names)} textures muted, {source.stat().st_size-dest.stat().st_size} bytes saved', file=sys.stderr)
        except (OSError, ValueError, StopIteration, struct.error) as error:
            print(f'ALF_FX skip {name}: {error}', file=sys.stderr)
    return result
