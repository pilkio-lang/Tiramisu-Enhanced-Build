#!/usr/bin/env python3
"""Use a bounded real wait rather than a CPU-speed-dependent spin in the WinMM guest test."""
from pathlib import Path
import sys
root=Path(sys.argv[1])
p=root/'src/guest/guest_winmm.c'; b=root/'tools/build-test.sh'
s=p.read_text(); t=b.read_text()
def replace(s,old,new):
    if s.count(old)!=1: raise SystemExit('WinMM test anchor mismatch: '+old)
    return s.replace(old,new,1)
s=replace(s,'__attribute__((dllimport)) u32 GSTD timeGetTime(void);','__attribute__((dllimport)) void GSTD Sleep(u32 ms);\n__attribute__((dllimport)) u32 GSTD timeGetTime(void);')
s=replace(s,'''  // 2. clock nondecreasing across a busy window, and actually advances
  const u32 t0 = timeGetTime();
  u32 t1 = t0;
  for (volatile int i = 0; i < 3000000; ++i) {}
  t1 = timeGetTime();
  if (t1 >= t0) bits |= 0x02u;
  if (t1 > t0) bits |= 0x04u;''','''  // 2. Clock must advance after a bounded real wait, irrespective of CPU speed.
  // Unsigned elapsed time also handles the documented 32-bit clock wrap.
  const u32 t0 = timeGetTime();
  u32 prev = t0;
  int monotonic = 1, advanced = 0;
  for (u32 i = 0; i < 100; ++i) {
    Sleep(1);
    const u32 now = timeGetTime();
    const u32 delta = now - prev;
    if (delta > 0x7fffffffu) { monotonic = 0; break; }
    if (delta != 0) advanced = 1;
    prev = now;
    if (advanced) break;
  }
  if (monotonic) bits |= 0x02u;
  if (monotonic && advanced) bits |= 0x04u;''')
s=s.replace('//   0x04 clock advances (within a busy-spin window)','//   0x04 clock advances (within a bounded polling window)')
t=replace(t,'"$LLD_LINK" "$out/guest_winmm.obj" "$out/winmm.lib" \\', '"$LLD_LINK" "$out/guest_winmm.obj" "$out/winmm.lib" "$out/kernel32.lib" \\')
d=root/'src/guest/kernel32.def'
u=replace(d.read_text(),'    GetProcessHeap\n','    GetProcessHeap\n    Sleep\n')
p.write_text(s);b.write_text(t);d.write_text(u)
print('PASS: WinMM timing test uses bounded Sleep(1) polling; frozen/backwards clocks still fail')
