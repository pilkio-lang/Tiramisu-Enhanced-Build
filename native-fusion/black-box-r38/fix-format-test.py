#!/usr/bin/env python3
"""Match documented Win32 calling conventions and exercise PE32 formatting."""
from pathlib import Path
import sys
p=Path(sys.argv[1])/'tests/test_telemetry_fixes.cpp'
s=p.read_text()
def once(old,new):
 global s
 if s.count(old)!=1: raise SystemExit('Unexpected telemetry test anchor: '+old[:100])
 s=s.replace(old,new,1)
once('''            x86_is_cdecl("user32.dll", "wvsprintfA") == 1 &&''','''            x86_is_cdecl("user32.dll", "wsprintfW") == 1 &&''')
once('''        "variadic wsprintf/printf family is cdecl (guest cleans its stack)");''','''        "variadic wsprintf/printf family is cdecl (guest cleans its stack)");
  // Winuser.h: WINAPI wvsprintf A/W takes a fixed va_list parameter.
  check(x86_is_cdecl("user32.dll", "wvsprintfA") == 0 &&
            x86_is_cdecl("user32.dll", "wvsprintfW") == 0,
        "fixed-arity wvsprintf A/W is stdcall (callee cleans its stack)");''')
once('''  check(wvret == 5u && nargs == 3 && is_cdecl == 1 &&''','''  check(wvret == 5u && nargs == 3 && is_cdecl == 0 &&''')
once('''        "wvsprintfA copies its format string into the guest buffer");''','''        "wvsprintfA copies its format string into the guest buffer");
  memcpy(ctx.mem.base + kFmt, "%d-%s", 6);
  constexpr u32 kStr = 0x00021300;
  memcpy(ctx.mem.base + kStr, "NF", 3);
  x86_mem_write32(&ctx, kVa, 42);
  x86_mem_write32(&ctx, kVa+4, kStr);
  const u32 av = call("user32.dll", "wvsprintfA", {kOut, kFmt, kVa});
  check(av == 5u && nargs == 3 && is_cdecl == 0 &&
            strcmp(reinterpret_cast<const char*>(ctx.mem.base+kOut), "42-NF") == 0,
        "PE32 wvsprintfA reads 32-bit va_list slots and guest strings");
  const u32 an = call("user32.dll", "wsprintfA", {kOut, kFmt, 42, kStr});
  check(an == 5u && is_cdecl == 1 &&
            strcmp(reinterpret_cast<const char*>(ctx.mem.base+kOut), "42-NF") == 0,
        "PE32 wsprintfA reads inline variadic stack arguments");
  const u16 wide_fmt[] = {'%', 'd', '-', '%', 's', 0};
  const u16 wide_str[] = {'N', 'F', 0};
  const u16 wide_expected[] = {'4', '2', '-', 'N', 'F', 0};
  memcpy(ctx.mem.base+kFmt, wide_fmt, sizeof(wide_fmt));
  memcpy(ctx.mem.base+kStr, wide_str, sizeof(wide_str));
  const u32 wv = call("user32.dll", "wvsprintfW", {kOut, kFmt, kVa});
  check(wv == 5u && nargs == 3 && is_cdecl == 0 &&
            memcmp(ctx.mem.base+kOut, wide_expected, sizeof(wide_expected)) == 0,
        "PE32 wvsprintfW reads 32-bit va_list slots and UTF-16 strings");
  const u32 wn = call("user32.dll", "wsprintfW", {kOut, kFmt, 42, kStr});
  check(wn == 5u && is_cdecl == 1 &&
            memcmp(ctx.mem.base+kOut, wide_expected, sizeof(wide_expected)) == 0,
        "PE32 wsprintfW reads inline variadic UTF-16 arguments");
  memcpy(ctx.mem.base + kFmt, "CS1.6", 6);''')
p.write_text(s)
print('PASS: Win32 format ABI expectations corrected and PE32 ANSI/UTF-16 format tests added')
