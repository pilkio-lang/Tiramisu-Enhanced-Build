#!/usr/bin/env python3
"""Expose virtual legacy D3D9 modes only on the UWP PE32 backend."""
from pathlib import Path
import sys
root=Path(sys.argv[1])/'src/trt'
p=root/'nf_pe32_d3d9.inc'; s=p.read_text()
header=root/'nf_uwp_display_modes.h'
if header.exists(): raise SystemExit('Unexpected existing display policy')
header.write_text('''#pragma once
#include <cstdint>
namespace nf_uwp_modes {
struct Mode { uint32_t width,height,refresh,format; };
// These are virtual guest render sizes, not physical TV display modes.
// The UWP device allocator accepts X8R8G8B8 and sizes up to 2048x2048.
inline bool fits(uint32_t w,uint32_t h){return w&&h&&w<=2048&&h<=2048;}
inline constexpr Mode legacy[]={{640,480,60,22},{800,600,60,22},{1024,768,60,22},{1280,720,60,22},{1280,960,60,22},{1280,1024,60,22},{1600,900,60,22},{1920,1080,60,22}};
inline uint32_t enumerate(uint32_t adapter,uint32_t fmt,uint32_t w,uint32_t h,Mode* out){
 if(adapter||fmt!=22||!w||!h)return 0;
 uint32_t n=0;bool duplicate=false;
 for(const auto& m:legacy){if(out)out[n]=m;++n;duplicate|=m.width==w&&m.height==h;}
 if(!duplicate&&fits(w,h)){if(out)out[n]={w,h,60,fmt};++n;}
 return n;
}
inline bool get(uint32_t adapter,uint32_t fmt,uint32_t index,uint32_t w,uint32_t h,Mode& mode){
 Mode modes[9]{};auto n=enumerate(adapter,fmt,w,h,modes);
 if(index>=n)return false;
 mode=modes[index];return true;
}
}
''')
def once(old,new):
 global s
 if s.count(old)!=1:raise SystemExit('Unexpected display anchor: '+old[:100])
 s=s.replace(old,new,1)
once('#include "nf_uwp_device_profile.h"','#include "nf_uwp_device_profile.h"\n#include "nf_uwp_display_modes.h"')
once('    // Expose the backend\'s one virtual display mode.','''    // UWP renders into guest-sized textures independently of the TV output.
    // Keep the original one-mode policy for all other backends.
    if(root&&nf_uwp_config&&(slot->slot==6||slot->slot==7)){
        auto h=trt_d3d9_hooks_get();
        if(slot->slot==6){
            *result=nf_uwp_modes::enumerate(a[1],a[2],h->width,h->height,nullptr);
            if(c->log){char line[160];snprintf(line,sizeof(line),"NF UWP MODE_COUNT adapter=%u fmt=%u count=%u host=%ux%u",a[1],a[2],*result,h->width,h->height);c->log(line);}
            return true;
        }
        if(!a[4]||!x86_nt_span(c,a[4],16))return true;
        nf_uwp_modes::Mode mode{};
        if(!nf_uwp_modes::get(a[1],a[2],a[3],h->width,h->height,mode))return true;
        x86_mem_write32(c,a[4],mode.width);x86_mem_write32(c,a[4]+4,mode.height);
        x86_mem_write32(c,a[4]+8,mode.refresh);x86_mem_write32(c,a[4]+12,mode.format);
        *result=0;
        if(c->log){char line[160];snprintf(line,sizeof(line),"NF UWP ENUM_MODE index=%u %ux%u refresh=%u fmt=%u",a[3],mode.width,mode.height,mode.refresh,mode.format);c->log(line);}
        return true;
    }
    // Expose the backend's one virtual display mode.''')
p.write_text(s)
print('PASS: UWP-only virtual display policy and actual enumeration logging')
