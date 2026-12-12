#!/usr/bin/env python3
"""Restore archived Unix execute bits in the R38 source preparation."""
from pathlib import Path
import sys
p=Path(sys.argv[1])
s=p.read_text()
old=' z.extractall(a.output)\n'
new=''' z.extractall(a.output)
 # Python zipfile does not preserve POSIX execute permissions.
 import stat
 restored=0
 for f in z.infolist():
  mode=f.external_attr >> 16
  if f.create_system == 3 and stat.S_ISREG(mode) and mode & 0o111:
   target=a.output / f.filename
   if not target.is_file() or target.is_symlink():raise SystemExit('Unexpected executable archive entry: '+f.filename)
   target.chmod(target.stat().st_mode | (mode & 0o111))
   restored+=1
 print('NF_R38 EXECUTABLE_MODES_RESTORED',restored)
'''
if s.count(old)!=1: raise SystemExit('Unexpected prepare.py extraction anchor')
p.write_text(s.replace(old,new))
