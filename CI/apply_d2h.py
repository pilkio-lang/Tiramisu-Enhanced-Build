#!/usr/bin/env python3
"""Native Fusion D2H phase 6. Pinned source-only overlay; no compiler or network."""
from pathlib import Path
import sys,hashlib,base64,lzma,json
def payload():
 paths=Path(__file__).resolve().parent/'d2h_payload'
 raw=b''.join((paths/f'part{i}.txt').read_bytes() for i in range(8))
 if len(raw)!=30716 or hashlib.sha256(raw).hexdigest()!='6f77608418bcbe78cad0a6cc203ba74b2f5bd32c335c7ca4e2726e66dc68093b':raise ValueError('D2H payload mismatch')
 return raw
M=json.loads(lzma.decompress(base64.b64decode(payload(),validate=True)))
sha=lambda b:hashlib.sha256(b).hexdigest()
def read(p):return p.read_bytes()
def verify(tree,raw,count):
 rows=dict((n,h) for h,n in (s.split('  ',1) for s in raw.decode('utf-8').splitlines()))
 if len(rows)!=count:raise ValueError('manifest count')
 for n,h in rows.items():
  p=tree/n
  if not p.is_file() or p.is_symlink() or sha(read(p))!=h:raise ValueError('pin mismatch '+n)
 return rows
def encode(rows):return ''.join(f'{h}  {n}\n' for n,h in sorted(rows.items())).encode('utf-8')
def put(tree,n,b):
 p=tree/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
def once(b,a,z):
 if b.count(a)!=1:raise ValueError('anchor mismatch '+str(a))
 return b.replace(a,z,1)
def collect(tree,rows,kind):
 writes={}
 for e in M['entries']:
  if e['tree']!=kind:continue
  n=e['path'];p=tree/n
  if rows.get(n)!=e['before']:raise ValueError('preimage manifest '+n)
  if e['before'] is None and p.exists():raise ValueError('unexpected preexisting file '+n)
  raw=read(p) if p.exists() else b''
  if e['before'] is not None and sha(raw)!=e['before']:raise ValueError('preimage bytes '+n)
  if e['ref']:
   raw=read(tree/e['ref'])
   if sha(raw)!=e['refsha']:raise ValueError('reference bytes '+n)
  lines=raw.decode('utf-8').splitlines(keepends=True)
  for i,j,b in reversed(e['ops']):lines[i:j]=[b]
  post=''.join(lines).encode('utf-8')
  if sha(post)!=e['after']:raise ValueError('postimage mismatch '+n)
  writes[n]=post
 return writes
def main():
 if len(sys.argv)==3 and sys.argv[1]=='--prepared':
  root=Path(sys.argv[2]).resolve();package=Path(__file__).resolve().parents[1]
  raw=read(root/'desktop-source.sha256');deps=read(package/'D2E_OVERLAY/d2e-mojo-post.sha256')
  if sha(raw)!=M['reference']['desktop-source.sha256'] or sha(deps)!=M['reference']['mojoshader.sha256']:raise ValueError('exact D2G prepared required')
  rows=verify(root,raw,557);verify(root,deps,44);writes=collect(root,rows,'engine')
  for n,b in writes.items():rows[n]=sha(b)
  post=encode(rows)
  if len(rows)!=M['engine_count'] or sha(post)!=M['engine_after']:raise ValueError('engine post manifest')
  for n,b in writes.items():put(root,n,b)
  put(root,'desktop-source.sha256',post);verify(root,post,M['engine_count']);verify(root,deps,44)
  print('D2H6_PREPARED_PASS',len(rows),'runtime + 44 dependencies');return
 if len(sys.argv)!=2:raise SystemExit('usage: apply_d2h.py exact-D2G-package')
 root=Path(sys.argv[1]).resolve();raw=read(root/'SHA256SUMS')
 if sha(raw)!=M['reference']['package.sha256']:raise ValueError('exact D2G package required')
 rows=verify(root,raw,693);writes=collect(root,rows,'package')
 writes['D2H_OVERLAY/apply_d2h.py']=read(Path(__file__).resolve())
 for i in range(8):
  name=f'd2h_payload/part{i}.txt'
  writes['D2H_OVERLAY/'+name]=read(Path(__file__).resolve().parent/name)
 prep=read(root/'TOOLS/prepare_sources.py');a=b" subprocess.run([sys.executable,'-B',ROOT/'D2G_OVERLAY/apply_d2g.py','--prepared',out],check=True)\n"
 writes['TOOLS/prepare_sources.py']=once(prep,a,a+b" subprocess.run([sys.executable,'-B',ROOT/'D2H_OVERLAY/apply_d2h.py','--prepared',out],check=True)\n")
 check=read(root/'TOOLS/check_prepared.py');check=once(check,M['reference']['desktop-source.sha256'].encode(),M['engine_after'].encode()).replace(b'D2G prepared',b'D2H6 prepared');writes['TOOLS/check_prepared.py']=check
 for n,b in writes.items():put(root,n,b);rows[n]=sha(b)
 put(root,'SHA256SUMS',encode(rows));verify(root,read(root/'SHA256SUMS'),len(rows))
 print('D2H6_PACKAGE_PASS',len(rows),'pins',M['engine_count'],'prepared pins',M['engine_after'])
if __name__=='__main__':main()
