"""Extract only the reviewed, pinned D1X source ZIP into a new directory."""
import hashlib, stat, sys, zipfile
from pathlib import Path, PurePosixPath
EXPECTED='991dbd8488ed1c50558f77a4363a152c50bd2a475753f92ee44418b8118ec999'
archive,out=Path(sys.argv[1]),Path(sys.argv[2])
if archive.stat().st_size!=4335201 or hashlib.sha256(archive.read_bytes()).hexdigest()!=EXPECTED:raise SystemExit('D1X source archive pin mismatch')
if out.exists():raise SystemExit('output must be new')
with zipfile.ZipFile(archive) as z:
 members=z.infolist()
 if len(members)!=650 or sum(m.file_size for m in members)>24*1024*1024:raise SystemExit('inventory mismatch')
 names=set()
 for m in members:
  n=m.filename;p=PurePosixPath(n)
  if m.is_dir() or p.is_absolute() or n!=p.as_posix() or '\\' in n or ':' in n or '..' in p.parts or n.casefold() in names or stat.S_ISLNK(m.external_attr>>16):raise SystemExit('unsafe member')
  names.add(n.casefold())
 if z.testzip() is not None:raise SystemExit('CRC mismatch')
 out.mkdir(parents=True)
 z.extractall(out)
seen=set()
for row in (out/'SHA256SUMS').read_text(encoding='utf-8').splitlines():
 digest,name=row.split('  ',1)
 p=PurePosixPath(name)
 if name.casefold() not in names or name.casefold() in seen or name=='SHA256SUMS' or name!=p.as_posix() or p.is_absolute() or '..' in p.parts:raise SystemExit('manifest inventory mismatch')
 if hashlib.sha256((out/name).read_bytes()).hexdigest()!=digest:raise SystemExit('source digest mismatch: '+name)
 seen.add(name.casefold())
if seen!=names-{'sha256sums'}:raise SystemExit('incomplete manifest')
print('PASS: 650 source-package entries, 649 SHA-256 pins, no game data in reviewed archive')
