#!/usr/bin/env python3
"""Restore the qualified decoded-block path and guest display policy on UWP.
Keep runtime changes independent of titles and the 16 archived engine patches.
"""
from pathlib import Path
import sys
root=Path(sys.argv[1])
def edit(rel, pairs):
 p=root/rel; s=p.read_text()
 for old,new in pairs:
  if s.count(old)!=1: raise SystemExit(f'Unexpected anchor {rel}: {old[:120]}')
  s=s.replace(old,new,1)
 p.write_text(s)
header=root/'src/trt/nf_uwp_launch_policy.h'
if header.exists(): raise SystemExit('Existing launch policy; clean source required')
header.write_text('''#pragma once
#include <cstdint>
namespace nf_uwp_launch {
inline constexpr bool use_cache(bool force_interpreter){return !force_interpreter;}
inline constexpr bool log_timer_success(uint64_t n){return n>0&&(n<=8||n%128==0);}
}
''')
edit('src/host/main.cpp', [
 ('#include "nf_host_catalogue.hpp"','#include "nf_host_catalogue.hpp"\n#include "../trt/nf_uwp_launch_policy.h"'),
 ('  guest_run_result r{};\n  if (name != "selftest") {','  guest_run_result r{};\n  const auto nf_launch_start=std::chrono::steady_clock::now();\n  if (name != "selftest") {'),
 ('    if (name != "selftest") xctx.insn_limit = 250000000ULL;', '''    if (name != "selftest") {
      xctx.insn_limit = 250000000ULL;
      // The x86 "JIT" is a decoded-block cache, not native executable code.
      // A file in LocalState selects the interpreter for diagnosis, no rebuild.
      const std::string nf_force_path=g_local_state+"\\\\nf-force-interpreter.txt";
      const bool nf_force_interpreter=GetFileAttributesA(nf_force_path.c_str())!=INVALID_FILE_ATTRIBUTES;
      xctx.jit_enabled=nf_uwp_launch::use_cache(nf_force_interpreter)?1:0;
    }'''),
 ('    checkpoint_phase(longan::launch_phase::x86_execution);\n#ifdef _WIN32','''    const auto nf_exec_start=std::chrono::steady_clock::now();
    snprintf(line,sizeof(line),"NF_R38 TIMING_PREP_MS=%lld",(long long)std::chrono::duration_cast<std::chrono::milliseconds>(nf_exec_start-nf_launch_start).count());
    longan::log_line(line);
    checkpoint_phase(longan::launch_phase::x86_execution);
#ifdef _WIN32'''),
 ('    x86_mem_free(&xctx);\n    return r;', '''    x86_jit_stats nf_stats{};x86_jit_get_stats(&xctx,&nf_stats);
    snprintf(line,sizeof(line),"NF_R38 TIMING_EXEC_MS=%lld cache_insns=%llu decoded=%llu evictions=%llu",(long long)std::chrono::duration_cast<std::chrono::milliseconds>(std::chrono::steady_clock::now()-nf_exec_start).count(),nf_stats.insns,nf_stats.decoded,nf_stats.evictions);
    longan::log_line(line);
    const auto nf_cleanup_start=std::chrono::steady_clock::now();
    x86_mem_free(&xctx);
    snprintf(line,sizeof(line),"NF_R38 TIMING_CLEANUP_MS=%lld",(long long)std::chrono::duration_cast<std::chrono::milliseconds>(std::chrono::steady_clock::now()-nf_cleanup_start).count());
    longan::log_line(line);
    return r;''')])
edit('src/trt/x86_bridge.cpp',[
 ('#include "nf_runtime_flags.hpp"','#include "nf_runtime_flags.hpp"\n#include "nf_uwp_launch_policy.h"'),
 ('static uint32_t nf_timer32_next=1;', '''static uint32_t nf_timer32_next=1;
// Do not change any timer scheduling, callback, or synchronization semantics.
// UWP log_line flushes every line under a shared lock; sample successes only.
static void nf_timer32_report(x86_context* c,bool created,bool ok){
    if(!c||!c->log)return;
    if(!ok){c->log("NF 052 TIMER32 CALLBACK FAILED");return;}
#if defined(_WIN32) && defined(NF_BLACK_BOX_COLLECTION)
    static std::atomic<uint64_t> creates{0},fires{0};
    const uint64_t n=(created?creates:fires).fetch_add(1,std::memory_order_relaxed)+1;
    if(nf_uwp_launch::log_timer_success(n)){
        char line[128];snprintf(line,sizeof(line),"NF 052 TIMER32 %s process_total=%llu",created?"CREATED":"FIRE OK",(unsigned long long)n);c->log(line);
    }
#else
    c->log(created?"NF 052 TIMER32 CREATED":"NF 052 TIMER32 FIRE OK");
#endif
}'''),
 ('        if(c.log)c.log(ok?"NF 052 TIMER32 FIRE OK":"NF 052 TIMER32 CALLBACK FAILED");','        nf_timer32_report(&c,false,ok);'),
 ('    if(ctx->log)ctx->log("NF 052 TIMER32 CREATED");return t->id;','    nf_timer32_report(ctx,true,true);return t->id;')])
# Match the initial virtual desktop used by the historic EGL harness. The actual
# TV swap chain and guest render target remain completely independent.
edit('src/trt/nf_pe32_d3d9.inc',[
 ('    // Expose the backend\'s one virtual display mode.','''    if(root&&nf_uwp_config&&slot->slot==8){
        if(a[1]||!x86_nt_span(c,a[2],16))return true;
        const auto mode=nf_uwp_modes::legacy[0];
        x86_mem_write32(c,a[2],mode.width);x86_mem_write32(c,a[2]+4,mode.height);
        x86_mem_write32(c,a[2]+8,mode.refresh);x86_mem_write32(c,a[2]+12,mode.format);
        *result=0;if(c->log)c->log("NF UWP CURRENT_MODE 640x480 fmt=22 virtual desktop");return true;
    }
    // Expose the backend's one virtual display mode.'''),
 ('                if(a[1]||!x86_nt_span(c,a[2],16)||!hooks->width||!hooks->height)return true;\n                u32 display[4]={};','''                if(a[1]||!x86_nt_span(c,a[2],16)||!hooks->width||!hooks->height)return true;
                if(nf_uwp_config){
                    const auto mode=nf_uwp_modes::legacy[0];
                    x86_mem_write32(c,a[2],mode.width);x86_mem_write32(c,a[2]+4,mode.height);
                    x86_mem_write32(c,a[2]+8,mode.refresh);x86_mem_write32(c,a[2]+12,mode.format);
                    *result=0;if(c->log)c->log("NF UWP DEVICE_DISPLAY_MODE 640x480 fmt=22 virtual desktop");return true;
                }
                u32 display[4]={};'''),
 ('        if(!nf_r28_profile){*result=nf_noimpl;return true;}\n        if(a[1]||a[2]!=1)return true;','''        if(!nf_r28_profile){
            if(nf_uwp_config&&c->log){char line[128];snprintf(line,sizeof(line),"NF UWP CAPS_UNQUALIFIED slot=%u adapter=%u type=%u hr=80004001",slot->slot,a[1],a[2]);c->log(line);}
            *result=nf_noimpl;return true;
        }
        if(a[1]||a[2]!=1)return true;'''),
 ('            case 7:if(nf_caps_write(c,a[1],nf_d9.creation[0],nf_d9.creation[1]))*result=0;return true;', '''            case 7:if(nf_caps_write(c,a[1],nf_d9.creation[0],nf_d9.creation[1]))*result=0;else if(nf_uwp_config&&c->log)c->log("NF UWP DEVICE_CAPS_UNQUALIFIED");return true;'''),
 ('                if(!nf_r33_validate){*result=nf_noimpl;return true;}','''                if(!nf_r33_validate){if(nf_uwp_config&&c->log)c->log("NF UWP VALIDATE_UNQUALIFIED");*result=nf_noimpl;return true;}''')])
print('PASS: cached x86 launch with local fallback, stage timings, sampled timer logs, virtual current mode, explicit capability diagnostics')
