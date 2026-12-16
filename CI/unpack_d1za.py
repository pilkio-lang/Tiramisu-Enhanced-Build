"""Verify the reviewed source-only D1ZA delta, then apply it to pinned D1Y."""
import hashlib, stat, subprocess, sys, zipfile
from pathlib import Path, PurePosixPath
archive,out,base=map(Path,sys.argv[1:])
expected='806af98b47bc394fae5e70a2da7222e92d12cf615bd178368c97c13e695ae4d7'
if archive.stat().st_size!=159725 or hashlib.sha256(archive.read_bytes()).hexdigest()!=expected:raise SystemExit('D1ZA archive mismatch')
if out.exists():raise SystemExit('D1ZA output must be new')
with zipfile.ZipFile(archive) as z:
 members=z.infolist();names=set()
 if len(members)!=27 or sum(m.file_size for m in members)!=628970:raise SystemExit('D1ZA inventory mismatch')
 for m in members:
  n=m.filename;p=PurePosixPath(n)
  if m.is_dir() or p.is_absolute() or n!=p.as_posix() or '\\' in n or ':' in n or '..' in p.parts or n.casefold() in names or stat.S_ISLNK(m.external_attr>>16):raise SystemExit('unsafe member')
  names.add(n.casefold())
 if z.testzip() is not None:raise SystemExit('D1ZA CRC mismatch')
 out.mkdir(parents=True);z.extractall(out)
seen=set()
for row in (out/'SHA256SUMS').read_text(encoding='utf-8').splitlines():
 digest,name=row.split('  ',1);p=PurePosixPath(name)
 if name.casefold() not in names or name.casefold() in seen or name=='SHA256SUMS' or name!=p.as_posix() or p.is_absolute() or '..' in p.parts:raise SystemExit('manifest inventory mismatch')
 if hashlib.sha256((out/name).read_bytes()).hexdigest()!=digest:raise SystemExit('D1ZA digest mismatch: '+name)
 seen.add(name.casefold())
if seen!=names-{'sha256sums'}:raise SystemExit('incomplete manifest')
subprocess.run([sys.executable,'-B',out/'PATCH/install_into_d1y.py',base],check=True)
print('D1ZA source overlay installed: 26/26 delta pins verified')
