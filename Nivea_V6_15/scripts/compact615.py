"""Losslessly re-pack Blender seekable Zstandard frames. Read-only source. Verify unpacked byte identity."""
import ctypes as ct,sys,hashlib,struct,os,itertools,concurrent.futures
from pathlib import Path
src=Path(sys.argv[1]);out=Path(sys.argv[2]);assert out.resolve()!=src.resolve()
z=ct.CDLL(sys.argv[3] if len(sys.argv)>3 else 'libzstd.so.1')
for name,typ in [('ZSTD_decompress',[ct.c_void_p,ct.c_size_t,ct.c_void_p,ct.c_size_t]),('ZSTD_compress',[ct.c_void_p,ct.c_size_t,ct.c_void_p,ct.c_size_t,ct.c_int]),('ZSTD_compressBound',[ct.c_size_t])]:
 f=getattr(z,name);f.argtypes=typ;f.restype=ct.c_size_t
def decode(blob):
    n,flag,magic=struct.unpack('<IBI',blob[-9:])
    assert not flag and magic==0x8F92EAB1
    table=len(blob)-9-n*8;pos=0
    assert struct.unpack_from('<II',blob,table-8)==(0x184D2A5E,9+n*8)
    for size,raw in struct.iter_unpack('<II',blob[table:-9]):
        buf=ct.create_string_buffer(raw)
        assert z.ZSTD_decompress(buf,raw,blob[pos:pos+size],size)==raw
        pos+=size
        yield buf.raw
    assert pos==table-8
def compress(raw):
    bound=z.ZSTD_compressBound(len(raw));buf=ct.create_string_buffer(bound)
    size=z.ZSTD_compress(buf,bound,raw,len(raw),19)
    assert size<=bound
    return buf.raw[:size],len(raw)
raw=b''.join(decode(src.read_bytes()))
assert raw.startswith(b'BLENDER')
if '--public' in sys.argv:
    import re
    # Only clear complete historical paths and stale buffer tails, never active packed resources.
    legacy=re.findall(rb'(?i)[cd]:\\Users\\[^\\\0]+\\Documents(?:\\[a-z0-9_ .\\-]+\.blend)?\0',raw)
    assert all(x.endswith((b'Documents\0',b'.blend\0')) for x in legacy)
    for x in set(legacy):
        dst=b'//'+(x.split(b'\\')[-1] if x.endswith(b'.blend\0') else b'')
        raw=raw.replace(x,dst.ljust(len(x),b'\0'))
    raw=re.sub(rb'(?<=\x00)(?:ork\\|\\)?atelier615\\pigment\\[a-zA-Z_0-9]+\.png\x00',lambda m:b'\x00'*len(m[0]),raw)
    assert b':\\users\\' not in raw.lower() and b'atelier615' not in raw.lower()
    print('Scrubbed',len(legacy),'stale path records',flush=True)
print('Unpacked',len(raw),hashlib.sha256(raw).hexdigest(),flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
    step=4*1024**2
    batches=[(raw[j:j+step]) for j in range(0,len(raw),step)]
    streams=list(pool.map(compress,batches))
table=b''.join(struct.pack('<II',len(data),n) for data,n in streams)+struct.pack('<IBI',len(streams),0,0x8F92EAB1)
dst=b''.join(data for data,n in streams)+struct.pack('<II',0x184D2A5E,len(table))+table
assert b''.join(decode(dst))==raw
out.write_bytes(dst)
print('Verified bytes',src.stat().st_size,'->',len(dst),'slack',100*1024**2-len(dst),flush=True)
