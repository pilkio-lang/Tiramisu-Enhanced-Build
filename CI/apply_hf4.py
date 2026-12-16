#!/usr/bin/env python3
"""D1X HF4: provide Desktop's real DXGI memory diagnostic callback."""
import hashlib,json,sys
from pathlib import Path
root=Path(sys.argv[1]).resolve()
def sha(b):return hashlib.sha256(b).hexdigest()
m=root/'SHA256SUMS';raw=m.read_bytes()
if sha(raw)!='df01d0a4dcc66dcba59455f990932cd8606c82eaa5224381642497baf1c3e914':raise SystemExit('HF4 requires exact HF3 manifest')
rows={n:h for h,n in (l.split('  ',1) for l in raw.decode('utf-8').splitlines())}
assert len(rows)==649
for n,h in rows.items():
 p=root/n
 if not p.is_file() or p.is_symlink() or sha(p.read_bytes())!=h:raise SystemExit('HF4 source mismatch: '+n)
n='DESKTOP/win32.cpp';p=root/n;b=p.read_bytes()
if sha(b)!='50949d9a70ffc435e6e5b6bde7431f0c8d284f8dc3623a492fb8598e716d099f':raise SystemExit('HF4 host mismatch')
def once(s,a,z):
 if s.count(a)!=1:raise SystemExit('HF4 anchor mismatch')
 return s.replace(a,z,1)
b=once(b,b'#include <dxgi1_2.h>\n',b'#include <dxgi1_2.h>\n#include <dxgi1_4.h>\n')
b=once(b,b'int main(int argc,char**argv)',b'''// Desktop implementation of the historical first-present memory sample.
// This diagnostic runs on the guest worker; no Vulkan device is required.
extern "C" void trt_video_sample_log(void){
 if(!device){log("NF DESKTOP VIDEO_SAMPLE unavailable=no_device");return;}
 ComPtr<IDXGIDevice> dx;ComPtr<IDXGIAdapter> adapter;ComPtr<IDXGIAdapter3> a3;
 if(FAILED(device.As(&dx))||FAILED(dx->GetAdapter(adapter.GetAddressOf()))||FAILED(adapter.As(&a3))){log("NF DESKTOP VIDEO_SAMPLE unavailable=adapter3");return;}
 const DXGI_MEMORY_SEGMENT_GROUP groups[]={DXGI_MEMORY_SEGMENT_GROUP_LOCAL,DXGI_MEMORY_SEGMENT_GROUP_NON_LOCAL};
 const char* names[]={"local","nonlocal"};
 for(unsigned i=0;i<2;++i){DXGI_QUERY_VIDEO_MEMORY_INFO info{};HRESULT h=a3->QueryVideoMemoryInfo(0,groups[i],&info);char msg[240];
  if(SUCCEEDED(h))std::snprintf(msg,sizeof msg,"NF DESKTOP VIDEO_SAMPLE segment=%s usage_bytes=%llu budget_bytes=%llu",names[i],(unsigned long long)info.CurrentUsage,(unsigned long long)info.Budget);
  else std::snprintf(msg,sizeof msg,"NF DESKTOP VIDEO_SAMPLE segment=%s unavailable_hr=%08lx",names[i],(unsigned long)h);
  log(msg);
 }
}
int main(int argc,char**argv)''')
receipt={'before':rows[n],'after':sha(b)};p.write_bytes(b);rows[n]=sha(b)
m.write_bytes(''.join(f'{h}  {n}\n' for n,h in rows.items()).encode('utf-8'))
for n,h in rows.items():
 if sha((root/n).read_bytes())!=h:raise SystemExit('HF4 postimage mismatch: '+n)
print(json.dumps({'status':'PASS','unchanged':648,'changed':{'DESKTOP/win32.cpp':receipt},'runtime_sources_changed':0},indent=2))
