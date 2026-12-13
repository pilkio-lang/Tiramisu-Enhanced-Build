#!/usr/bin/env python3
"""PE32 UI structure and NLS/environment ABI corrections; no title-specific changes."""
from pathlib import Path
import sys
p=Path(sys.argv[1])/'src/trt/x86_bridge.cpp'
s=p.read_text()
def once(old,new):
 global s
 assert s.count(old)==1, 'R45 unexpected anchor: '+old
 s=s.replace(old,new,1)
once('{"kernel32","GetEnvironmentVariableA",2}', '{"kernel32","GetEnvironmentVariableA",3}')
once('{"kernel32","CompareStringW",6},', '{"kernel32","CompareStringW",6},{"kernel32","CompareStringA",6},')
once('        if (sym_eq(symbol, "MultiByteToWideChar")', '''        if (sym_eq(symbol, "CompareStringA") || sym_eq(symbol, "CompareStringW") || sym_eq(symbol, "GetStringTypeA")) P(0x14);
        if (sym_eq(symbol, "GetStringTypeW")) P(0x0A);
        if (sym_eq(symbol, "MultiByteToWideChar")''')
a='static int special_import(x86_context* ctx, const char* module, const char* symbol,\n                          const uint32_t* args, uint32_t* out) {'
once(a,a+'''
    // PAINTSTRUCT: Win32 = 64 bytes, Win64 = 72. Marshal explicitly.
    if (mod_eq(module,"user32") && (sym_eq(symbol,"BeginPaint") || sym_eq(symbol,"EndPaint"))) {
        *out=0;
        if (!x86_nt_span(ctx,args[1],64) || !nf_pe32_logically_readable(ctx,args[1],64)) {
            ctx->last_error=87;return 1;
        }
        void* fn=trt_resolve_symbol("user32.dll",symbol);
        if (!fn) {ctx->last_error=120;return 1;}
        alignas(8) u8 paint[72]{};
        void* hwnd=reinterpret_cast<void*>(uintptr_t(args[0]));
        if (sym_eq(symbol,"BeginPaint")) {
            using F=void*(TRT_BRIDGE_ABI*)(void*,void*);
            void* dc=reinterpret_cast<F>(fn)(hwnd,paint);
            if (!dc) return 1;
            if (uintptr_t(dc)>UINT32_MAX) {ctx->last_error=6;return 1;}
            *out=u32(uintptr_t(dc));
            x86_mem_write32(ctx,args[1],*out);
            xg_write(ctx,args[1]+4,paint+8,60);
        } else {
            const u64 dc=x86_mem_read32(ctx,args[1]);
            memcpy(paint,&dc,8);
            xg_read(ctx,args[1]+4,paint+8,60);
            using F=int(TRT_BRIDGE_ABI*)(void*,const void*);
            *out=u32(reinterpret_cast<F>(fn)(hwnd,paint));
        }
        return 1;
    }
''')
p.write_text(s)
print('PASS: R45 explicit PE32 PAINTSTRUCT and NLS/environment argument ABI')
