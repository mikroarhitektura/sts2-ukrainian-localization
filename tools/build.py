"""Build release/: UkrainianLocalization.pck (old mod pck with localization replaced from work/ua),
UkrainianLocalization.dll (mod/src), UkrainianLocalization.json (manifest), BalsamiqSans-OFL.txt (license of the font embedded in the DLL)."""
import json,glob,os,struct,hashlib,shutil,subprocess,sys
sys.path.insert(0,os.path.dirname(__file__)); import pck
SRC_PCK='work/base_mod.pck'   # copy of the published mod pck (non-localization files are taken from it)
OUT='release'; ID='UkrainianLocalization'; ALIGN=16
os.makedirs(OUT,exist_ok=True)
f,hdr,ents=pck.read_index(SRC_PCK)
files=[]
for p,o,s,ef in ents:
    if '/localization/' in p: continue
    f.seek(o); files.append((p,f.read(s)))
for fp in sorted(glob.glob('work/ua/*.json')):
    d=json.load(open(fp,encoding='utf-8'))
    d={k:v for k,v in d.items() if v.strip()}   # empty -> English fallback
    files.append((f'{ID}/localization/ukr/{os.path.basename(fp)}',json.dumps(d,ensure_ascii=False,indent=2).encode('utf-8')))
pad=lambda n:(-n)%ALIGN
out=bytearray(struct.pack('<4s4IIQQ',b'GDPC',3,hdr[1],hdr[2],hdr[3],2,0,0)+b'\0'*64)
out+=b'\0'*pad(len(out)); base=len(out)
dirent=[]
for p,data in files:
    dirent.append((p,len(out)-base,len(data),hashlib.md5(data).digest()))
    out+=data+b'\0'*pad(len(data))
diroff=len(out)
out+=struct.pack('<I',len(dirent))
for p,o,s,md5 in dirent:
    pb=p.encode('utf-8'); pb+=b'\0'*(4-len(pb)%4)
    out+=struct.pack('<I',len(pb))+pb+struct.pack('<QQ',o,s)+md5+struct.pack('<I',0)
struct.pack_into('<QQ',out,24,base,diroff)
open(f'{OUT}/{ID}.pck','wb').write(out)
subprocess.run(['dotnet','build','mod/src','-c','Release','-nologo','-v','q'],check=True)
shutil.copy(f'mod/src/bin/Release/net9.0/{ID}.dll',OUT)
shutil.copy('mod/manifest.json',f'{OUT}/{ID}.json')
shutil.copy('mod/fonts/OFL.txt',f'{OUT}/BalsamiqSans-OFL.txt')   # font embedded in the DLL: OFL must travel with it
if os.path.exists(f'{OUT}/Arvo-OFL.txt'): os.remove(f'{OUT}/Arvo-OFL.txt')   # font until v1.3.0
for x in ('pdb',):
    if os.path.exists(f'{OUT}/{ID}.{x}'): os.remove(f'{OUT}/{ID}.{x}')
# verify
_,h2,e2=pck.read_index(f'{OUT}/{ID}.pck')
g=open(f'{OUT}/{ID}.pck','rb')
for p,o,s,ef in e2:
    if p.endswith('.json'):
        g.seek(o); json.loads(g.read(s).decode('utf-8'))
print('pck ok:',len(e2),'files,',len(out),'bytes')
