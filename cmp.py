import subprocess,glob,os,sys,time,statistics,tempfile
from concurrent.futures import ThreadPoolExecutor
tool={'base':os.path.abspath(sys.argv[1]),'new':os.path.abspath(sys.argv[2])}
src=sorted(f for e in ('vert','frag','comp','geom','tesc','tese') for f in glob.glob('../base/Test/*.'+e))
tmp=tempfile.mkdtemp()
def one(t,f):
    o=os.path.join(tmp,t+os.path.basename(f)+'.spv')
    p=subprocess.run([tool[t],'-V','--auto-map-locations','--auto-map-bindings','-o',o,os.path.basename(f)],cwd=os.path.dirname(f),capture_output=True,timeout=60)
    return p.returncode,p.stdout.replace(o.encode(),b''),open(o,'rb').read() if os.path.exists(o) else b''
def pair(f): return f,one('base',f),one('new',f)
with ThreadPoolExecutor(4) as ex: res=list(ex.map(pair,src))
diff=[os.path.basename(f) for f,a,b in res if a!=b]; ok=[f for f,a,b in res if a[0]==0 and a[2]]
print(f'{len(src)} shaders, {len(ok)} compile to SPIR-V, {len(diff)} differ {diff[:10]}',flush=True)
assert len(ok)>500 and not diff
r={'base':[],'new':[]}
for n in range(9):
    for t in (('base','new') if n%2==0 else ('new','base')):
        s=time.perf_counter()
        for f in ok[:80]: one(t,f)
        r[t].append(time.perf_counter()-s)
b,w=(statistics.median(r[k]) for k in ('base','new'))
print(f'timing base={b:.3f}s new={w:.3f}s diff={(w/b-1)*100:+.2f}%')
