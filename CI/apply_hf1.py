#!/usr/bin/env python3
"""D1X HF1: restore SDK declarations for the one failing translation unit.
Only after the original archive has passed CI/unpack.py. No runtime edits.
"""
import hashlib, json, sys
from pathlib import Path

def sha(b): return hashlib.sha256(b).hexdigest()
root = Path(sys.argv[1]).resolve()
manifest = root / 'SHA256SUMS'
raw = manifest.read_bytes()
if sha(raw) != '9b93b9f17ae31385fd1303694a023d4f9b861fb8012d18ff706854de99fc93d2':
    raise SystemExit('HF1 original manifest mismatch')
rows = dict((n,h) for h,n in (line.split('  ',1) for line in raw.decode('utf-8').splitlines()))
if len(rows) != 649: raise SystemExit('HF1 original inventory mismatch')
for n,h in rows.items():
    p = root/n
    if not p.is_file() or p.is_symlink() or sha(p.read_bytes()) != h:
        raise SystemExit('HF1 original source mismatch: '+n)
changes = {
    'CMakeLists.txt': (
        '614bfdf4829a417296cab1dbbc8ddac250b1c217f8b8d71bde827a90db1db5d2',
        b'add_executable(NativeFusion.Desktop DESKTOP/launch.cpp DESKTOP/win32.cpp',
        b'# D1X HF1: historical UWP FAudio forced include supplied these SDK declarations.\nset_property(SOURCE "${NF_SOURCE}/src/trt/bridge_kernel32.cpp" APPEND PROPERTY COMPILE_OPTIONS /FIwindows.h)\nadd_executable(NativeFusion.Desktop DESKTOP/launch.cpp DESKTOP/win32.cpp'),
    'TOOLS/build_desktop.py': (
        '08ac1cf5873e295211df64378b372b7a8932feee00da976eff92d4c6ed73958b',
        b"run(['cmake','--build',out/'build','--parallel','1'],'build.log')",
        b"run(['cmake','--build',out/'build','--parallel','1','--','-k','0'],'build.log')"),
}
updated = {}
for n,(expected,old,new) in changes.items():
    b = (root/n).read_bytes()
    if sha(b) != expected or rows[n] != expected or b.count(old) != 1:
        raise SystemExit('HF1 patch anchor mismatch: '+n)
    updated[n] = b.replace(old,new,1)
receipt = {}
for n,b in updated.items():
    receipt[n] = {'before':rows[n],'after':sha(b)}
    (root/n).write_bytes(b)
    rows[n] = sha(b)
manifest.write_bytes(''.join(f'{h}  {n}\n' for n,h in rows.items()).encode('utf-8'))
for n,h in rows.items():
    if sha((root/n).read_bytes()) != h: raise SystemExit('HF1 postimage mismatch: '+n)
print(json.dumps({'status':'PASS','unchanged':647,'changed':receipt,'runtime_sources_changed':0},indent=2))
