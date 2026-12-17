"""Install the cumulative Desktop-only delta onto the verified HF2-R2 tree."""
from pathlib import Path
import base64,hashlib,io,lzma,struct,sys,zipfile
root=Path(sys.argv[1]).resolve()
sha=lambda b:hashlib.sha256(b).hexdigest()
def check(test,msg):
 if not test:raise RuntimeError('D2J5 '+msg)
def verify(blob,pin,count):
 check(sha(blob)==pin,'manifest SHA256')
 d={n:h for h,n in (l.split('  ',1) for l in blob.decode().splitlines())}
 check(len(d)==count,'file count')
 for n,h in d.items():
  p=root/n
  check(p.is_file() and not p.is_symlink() and sha(p.read_bytes())==h,'file '+n)
 return d
pre=verify((root/'SHA256SUMS').read_bytes(),'99ebbbab8652ffb0f8d524b77cd55571bdb9b7c2565103228f2c2d217bf88149',723)
parts=Path(__file__).parent/'d2j5_payload'
data=base64.b64decode(''.join((parts/('part%02d.txt'%i)).read_text('ascii').strip() for i in range(14)),validate=True)
check(sha(data)=='211f35a2710d17d813dfb85e127150b55201a398305d2b43429b0db870de33b6','payload')
# Restore deterministic tables of the two original 48k-function test fixtures.
def fixture(prefix):
 raw=bytearray(prefix)
 for i in range(1,48001):
  raw.extend(struct.pack('<BIBIB',5,i*0x9e3779b9&0xffffffff,0x35,i*0x85ebca6b&0xffffffff,0xc3))
  if i!=48000:raw.extend(bytes.fromhex('0f1f440000'))
 raw.extend(b'\xcc'*(0xbbe00-len(raw)))
 for i in range(48000):raw.extend(struct.pack('<I',0x401050+16*i))
 return bytes(raw)
with zipfile.ZipFile(io.BytesIO(lzma.decompress(data))) as z:
 manifest=z.read('SHA256SUMS')
 check(sha(manifest)=='da784416f0f18b97d18762e2f17ac88e3f95ea62a1bcaaa0903e8c983b38d25d','post manifest')
 post={n:h for h,n in (l.split('  ',1) for l in manifest.decode().splitlines())}
 check(pre.keys()<=post.keys(),'preservation')
 diff={n for n in post if post[n]!=pre.get(n)}
 check(set(z.namelist())==diff|{'SHA256SUMS'},'inventory')
 for n in sorted(diff):
  p=root/n
  check(root in p.resolve().parents and (n in pre or not p.exists()),'destination '+n)
  b=z.read(n)
  if n in ('D2J2_OVERLAY/ws48.exe','D2J2_OVERLAY/ws48perm.exe'):b=fixture(b)
  check(sha(b)==post[n],'new content '+n)
  p.parent.mkdir(parents=True,exist_ok=True)
  p.write_bytes(b)
 (root/'SHA256SUMS').write_bytes(manifest)
 verify(manifest,'da784416f0f18b97d18762e2f17ac88e3f95ea62a1bcaaa0903e8c983b38d25d',767)
 print('D2J5_PACKAGE_PASS',len(post),'changed or new',len(diff))
