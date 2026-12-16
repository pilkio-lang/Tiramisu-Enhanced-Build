#!/usr/bin/env python3
"""D1X HF2: restore the same SDK declarations for the two remaining failing units.
Run only after the pinned HF1. No runtime source edits or relaxed gates.
"""
import hashlib, json, sys
from pathlib import Path

def sha(b): return hashlib.sha256(b).hexdigest()
root = Path(sys.argv[1]).resolve()
manifest = root / 'SHA256SUMS'
raw = manifest.read_bytes()
if sha(raw) != 'ba62720160098329f3864e657bb030960e7f4aadb7a3e20527832159192a785b':
    raise SystemExit('HF2 requires exact HF1 manifest')
rows = dict((n,h) for h,n in (line.split('  ',1) for line in raw.decode('utf-8').splitlines()))
if len(rows) != 649: raise SystemExit('HF2 inventory mismatch')
for n,h in rows.items():
    p = root/n
    if not p.is_file() or p.is_symlink() or sha(p.read_bytes()) != h:
        raise SystemExit('HF2 source mismatch: '+n)
n = 'CMakeLists.txt'
b = (root/n).read_bytes()
old = b'set_property(SOURCE "${NF_SOURCE}/src/trt/bridge_kernel32.cpp" APPEND PROPERTY COMPILE_OPTIONS /FIwindows.h)'
new = b'''set_property(SOURCE
  "${NF_SOURCE}/src/trt/bridge_kernel32.cpp"
  "${NF_SOURCE}/src/trt/bridge_ntdll.cpp"
  "${NF_SOURCE}/src/trt/bridge_ole.cpp"
  APPEND PROPERTY COMPILE_OPTIONS /FIwindows.h)'''
if sha(b) != '1b144b9089282b0e02f98a62771ec088e5968341e6eb562e210d724c3e4e6264' or rows[n] != sha(b) or b.count(old) != 1:
    raise SystemExit('HF2 patch anchor mismatch')
updated = b.replace(old,new,1)
receipt = {'before':sha(b),'after':sha(updated)}
(root/n).write_bytes(updated)
rows[n] = sha(updated)
manifest.write_bytes(''.join(f'{h}  {n}\n' for n,h in rows.items()).encode('utf-8'))
for n,h in rows.items():
    if sha((root/n).read_bytes()) != h: raise SystemExit('HF2 postimage mismatch: '+n)
print(json.dumps({'status':'PASS','unchanged':648,'changed':{'CMakeLists.txt':receipt},'runtime_sources_changed':0},indent=2))
