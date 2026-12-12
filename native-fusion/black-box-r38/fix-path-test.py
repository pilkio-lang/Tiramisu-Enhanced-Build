#!/usr/bin/env python3
"""Exercise R38's mounted Win32 full-path contract, not the old basename stub."""
from pathlib import Path
import sys
p=Path(sys.argv[1])/'tests/test_pe32.cpp';s=p.read_text()
def once(old,new):
 global s
 if s.count(old)!=1: raise SystemExit('Unexpected PE32 test anchor: '+old[:100])
 s=s.replace(old,new,1)
once('''    trt_runtime_init(&be, dll_dir.c_str());
    x86_context dyn_ctx{};''','''    trt_runtime_init(&be, dll_dir.c_str());
    // Same VFS mapping as the host's game root, required by R38's path contract.
    trt_vfs_mount("z:", dll_dir.c_str());
    x86_context dyn_ctx{};''')
once('''    CHECK(strcmp(got_mod, "guest_lib32.dll") == 0,
          "GetModuleFileNameA returns mapped PE32 DLL name");''',r'''    const char expected_mod[] = "Z:\\guest_lib32.dll";
    CHECK(fnlen == sizeof(expected_mod)-1 && strcmp(got_mod, expected_mod) == 0 &&
          x86_mem_read8(&dyn_ctx, 0x00070400u + fnlen) == 0,
          "GetModuleFileNameA returns full mounted PE32 DLL path");
    x86_mem_write32(&dyn_ctx, dyn_ctx.regs.esp + 8u, 0x00070500u);
    const u32 wlen = x86_dispatch_import(&dyn_ctx, -1, "kernel32.dll", "GetModuleFileNameW", &nargs, &is_cdecl);
    bool wmatch = wlen == sizeof(expected_mod)-1;
    for (u32 i=0; i<sizeof(expected_mod); ++i)
      wmatch = wmatch && x86_mem_read16(&dyn_ctx, 0x00070500u + i*2u) == (u16)(u8)expected_mod[i];
    CHECK(wmatch, "GetModuleFileNameW returns full mounted UTF-16 DLL path");
    x86_mem_write32(&dyn_ctx, dyn_ctx.regs.esp + 8u, 0x00070600u);
    x86_mem_write32(&dyn_ctx, dyn_ctx.regs.esp + 12u, 4u);
    const u32 shortlen = x86_dispatch_import(&dyn_ctx, -1, "kernel32.dll", "GetModuleFileNameA", &nargs, &is_cdecl);
    CHECK(shortlen == 4u && dyn_ctx.last_error == 122 &&
          x86_mem_read8(&dyn_ctx, 0x00070600u) == 'Z' &&
          x86_mem_read8(&dyn_ctx, 0x00070601u) == ':' &&
          x86_mem_read8(&dyn_ctx, 0x00070602u) == '\\' &&
          x86_mem_read8(&dyn_ctx, 0x00070603u) == 0,
          "GetModuleFileNameA short buffer returns capacity and terminates");''')
p.write_text(s)
print('PASS: PE32 fixture uses real mounted path, ANSI/UTF-16 and truncation checks')
