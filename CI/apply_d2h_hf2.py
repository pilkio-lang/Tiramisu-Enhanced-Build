from pathlib import Path
import hashlib,json,sys,base64
sha=lambda b:hashlib.sha256(b).hexdigest()
def rows(raw):return {n:h for h,n in (s.split('  ',1) for s in raw.decode('utf-8').splitlines())}
def encode(rows):return ''.join(f'{h}  {n}\n' for n,h in sorted(rows.items())).encode('utf-8')
def verify(root,raw,count):
 r=rows(raw)
 if len(r)!=count:raise ValueError('manifest count')
 for n,h in r.items():
  p=root/n
  if not p.is_file() or p.is_symlink() or sha(p.read_bytes())!=h:raise ValueError('pin mismatch '+n)
 return r
def install(root,manifest,entries,expected,count,after,after_count):
 raw=manifest.read_bytes()
 if sha(raw)!=expected:raise ValueError('exact preimage manifest required: '+sha(raw))
 r=verify(root,raw,count);writes={}
 for e in entries:
  n=e['path'];p=root/n
  if r.get(n)!=e['before'] or (e['before'] is None and p.exists()):raise ValueError('preimage mismatch '+n)
  if 'text' in e:b=e['text'].encode('utf-8')
  elif 'binary' in e:b=base64.b64decode(e['binary'],validate=True)
  else:
   data=p.read_bytes()
   if sha(data)!=e['before']:raise ValueError('preimage bytes '+n)
   ls=data.decode('utf-8').splitlines(keepends=True)
   for i,j,z in reversed(e['ops']):ls[i:j]=[z]
   b=''.join(ls).encode('utf-8')
  if sha(b)!=e['after']:raise ValueError('postimage mismatch '+n)
  r[n]=e['after'];writes[n]=b
 post=encode(r)
 if len(r)!=after_count or sha(post)!=after:raise ValueError('post manifest mismatch '+sha(post))
 for n,b in writes.items():
  p=root/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
 manifest.write_bytes(post);verify(root,post,after_count)
 return sha(post)
import lzma
P=Path(__file__).resolve().parent/'d2h_hf2_payload'
def payload():
 raw=b''.join((P/f'part{i:02}.txt').read_bytes() for i in range(8))
 if len(raw)!=28940 or sha(raw)!='d75e6699c31fec771fce69c2bc8d663fc960184c63cf056fa91a440b8b1db285':raise ValueError('payload SHA256 mismatch')
 return json.loads(lzma.decompress(base64.b64decode(raw,validate=True)))
if __name__=='__main__':
 root=Path(sys.argv[1]).resolve();M=payload()
 h=install(root,root/'SHA256SUMS',M['entries'],M['base'],M['count'],M['after'],M['after_count'])
 print('D2H_HF2_PACKAGE_PASS',M['after_count'],h)
