#!/usr/bin/env python3
"""D1X HF3: desktop-only COFF telemetry linkage, retaining local logging."""
import hashlib,json,sys
from pathlib import Path
root=Path(sys.argv[1]).resolve()
def sha(b):return hashlib.sha256(b).hexdigest()
m=root/'SHA256SUMS';raw=m.read_bytes()
if sha(raw)!='e9ff8a2ec5f8df95bd9d9c62672e8d7749bb64fe28b2d60d48b5684cce4cc735':raise SystemExit('HF3 requires exact HF2 manifest')
rows={n:h for h,n in (l.split('  ',1) for l in raw.decode('utf-8').splitlines())}
assert len(rows)==649
for n,h in rows.items():
 p=root/n
 if not p.is_file() or p.is_symlink() or sha(p.read_bytes())!=h:raise SystemExit('HF3 source mismatch: '+n)
def once(s,a,b):
 if s.count(a)!=1:raise SystemExit('HF3 anchor mismatch: '+a[:120])
 return s.replace(a,b,1)
n='TOOLS/prepare_sources.py';s=(root/n).read_text(encoding='utf-8')
s=once(s,' rows=[];modified=[];original=', ''' # COFF does not implement these repeated ELF-style weak references safely.
 # Only Windows native Desktop requires strong declarations and a local sink.
 hooks={'bridge_d3d.cpp':['trt_telemetry_progress(const char* name)'],
        'bridge_d3d9.cpp':['trt_telemetry_progress(const char* name)','trt_telemetry_gfx_shader_fail(void)'],
        'bridge_steam.cpp':['trt_telemetry_progress(const char* name)'],
        'bridge_vulkan.cpp':['trt_telemetry_gfx_shader_fail(void)']}
 for f,names in hooks.items():
  p=out/'src/trt'/f;s=p.read_text()
  for name in names:
   decl='extern "C" void '+name
   s=once(s,decl+' __attribute__((weak));', '#if defined(_WIN32) && defined(NF_DESKTOP_NATIVE_ONLY)\\n'+decl+';\\n#else\\n'+decl+' __attribute__((weak));\\n#endif')
  p.write_text(s)
 rows=[];modified=[];original=''')
s=once(s,"'src/host/audio.cpp'},modified","'src/host/audio.cpp','src/trt/bridge_d3d.cpp','src/trt/bridge_d3d9.cpp','src/trt/bridge_steam.cpp','src/trt/bridge_vulkan.cpp'},modified")
s=once(s,'four scoped Desktop adaptations, 551 unchanged','eight scoped Desktop adaptations, 547 unchanged')
n2='DESKTOP/win32.cpp';w=(root/n2).read_text(encoding='utf-8')
w=once(w,'int main(int argc,char**argv)', '''// Strong local telemetry sinks for Windows COFF; no network or UWP telemetry.
extern "C" void trt_telemetry_progress(const char* name){if(name){char b[256];std::snprintf(b,sizeof b,"NF DESKTOP PROGRESS %.200s",name);log(b);}}
extern "C" void trt_telemetry_gfx_shader_fail(void){log("NF DESKTOP GRAPHICS_SHADER_FAIL");}
int main(int argc,char**argv)''')
receipt={}
for n,t in ((n,s),(n2,w)):
 b=t.encode('utf-8');receipt[n]={'before':rows[n],'after':sha(b)};(root/n).write_bytes(b);rows[n]=sha(b)
m.write_bytes(''.join(f'{h}  {n}\n' for n,h in rows.items()).encode('utf-8'))
for n,h in rows.items():
 if sha((root/n).read_bytes())!=h:raise SystemExit('HF3 postimage mismatch: '+n)
print(json.dumps({'status':'PASS','unchanged':647,'changed':receipt,'original_runtime_sources_changed':0},indent=2))
