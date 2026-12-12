#!/usr/bin/env python3
"""Restore only source-archive symlinks, never paths outside the verified source."""
import os, stat, sys, zipfile
from pathlib import Path
archive, dest=Path(sys.argv[1]),Path(sys.argv[2]).resolve()
with zipfile.ZipFile(archive) as z:
 entries=[]
 for f in z.infolist():
  if f.create_system!=3 or not stat.S_ISLNK(f.external_attr>>16): continue
  p=dest/f.filename; target=z.read(f).decode('utf-8')
  lexical=Path(os.path.abspath(p.parent/target))
  if os.path.isabs(target) or not lexical.is_relative_to(dest) or not p.parent.resolve().is_relative_to(dest): raise SystemExit('Unsafe archive link: '+f.filename)
  if p.is_symlink() or not p.is_file() or p.read_bytes()!=target.encode(): raise SystemExit('Unexpected extracted link: '+f.filename)
  entries.append((p,target))
 for p,target in entries:
  p.unlink(); p.symlink_to(target)
 for p,target in entries:
  if not p.resolve().is_relative_to(dest): raise SystemExit('Archive link escaped source: '+str(p))
 print('PASS: restored',len(entries),'source links; dangling upstream links:',sum(not p.exists() for p,_ in entries))
 for root in dest.iterdir():
  if (root/'src/trt').is_dir():
   mono=root/'third_party/mono/usr/lib/libmono-2.0.so.1'
   if not mono.is_file() or mono.open('rb').read(4)!=b'\x7fELF': raise SystemExit('Mono library not an ELF file')
   print('PASS: Mono library resolves to',mono.resolve().name)
