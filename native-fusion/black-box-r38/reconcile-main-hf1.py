#!/usr/bin/env python3
"""Reconcile the observed R49 host variant; restore production evidence before tests/build."""
import argparse, hashlib, importlib.util, json, os, pathlib, tempfile
MAIN='src/host/main.cpp'
ACTUAL='fcedeba336f3266bb887c72c1a26fad98f7dc347a23a8e0cd03fdaa70affb7ed'
CANONICAL='6816a3cd3266f5e7005e75b20472d8a932eb3d728652e5e4d1cf445ac26ffbfa'
R50='92e78c7b910605c37003dec445f2fbdad76e2a4512b7d18a50191ba36a719a6d'
FINAL='4fee42b74831f074ed2a3ad39c62407154df3530a9b2b5e720d89c5680190c4d'
RECONCILER='039b74ffbd60c1f073f8abe202ba1c4cfcaae7472123d2ef8bc85769719eefe0'
PAIRS=(
 (b'    const auto* lang=nf_r44_media_profile::choose([&](const char* rel){return nf_collection::readable(nf_collection::join(game_dir,rel));});\n',
  b'    const auto evidence=nf_r44_media_profile::inspect([&](const char* rel){return nf_collection::readable(nf_collection::join(game_dir,rel));});\n    const auto* lang=evidence.selected;\n    longan::log_line((std::string("NF R44 MEDIA_PROFILE complete=")+std::to_string(evidence.complete)+" partial="+std::to_string(evidence.partial)+" companion="+(evidence.companion?"present":"not-detected")).c_str());\n'),
 (b'      xctx.insn_limit = 250000000ULL;\n',
  b'      xctx.insn_limit = 250000000ULL;\n      // The x86 "JIT" is a decoded-block cache, not native executable code.\n      // A file in LocalState selects the interpreter for diagnosis, no rebuild.\n'),
)
def sha(b):return hashlib.sha256(b).hexdigest()
def transform(b,restore):
 before,after=(R50,FINAL) if restore else (ACTUAL,CANONICAL)
 if sha(b)!=before:raise ValueError('host source digest mismatch')
 for old,new in PAIRS:
  a,z=(old,new) if restore else (new,old)
  if b.count(a)!=1:raise ValueError('host evidence anchor mismatch')
  b=b.replace(a,z,1)
 if sha(b)!=after:raise ValueError('host result digest mismatch')
 return b
def load(p):
 if p.is_symlink() or sha(p.read_bytes())!=RECONCILER:raise ValueError('historical reconciler mismatch')
 spec=importlib.util.spec_from_file_location('nf23',p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def prepare(src,manifest,report,r):
 old=r.transform
 r.PINS[MAIN]=(ACTUAL,CANONICAL)
 r.transform=lambda n,b:transform(b,False) if n==MAIN else old(n,b)
 r.reconcile(src,r.manifest(manifest.read_bytes()),report)
def restore(src,manifest,report,r):
 src=src.resolve();report=report.resolve()
 if report.exists() or src==report or src in report.parents:raise ValueError('report must be new and outside source')
 m={}
 for line in manifest.read_text().splitlines():
  h,n=line.split('  ',1)
  if n in m or len(h)!=64 or any(c not in '0123456789abcdef' for c in h):raise ValueError('manifest entry mismatch')
  m[n]=h
 if len(m)!=20 or m.get(MAIN)!=R50:raise ValueError('unexpected Stage25 manifest')
 def verify(entries):
  for n,h in entries.items():
   if sha(r.checked(src,n).read_bytes())!=h:raise ValueError('source mismatch '+n)
 verify(m);target=r.checked(src,MAIN);old=target.read_bytes();new=transform(old,True);final={**m,MAIN:FINAL}
 report.mkdir(parents=True);fd,p=tempfile.mkstemp(prefix='.nf-hf1-',dir=target.parent);p=pathlib.Path(p);written=False
 try:
  with os.fdopen(fd,'wb') as f:f.write(new)
  os.chmod(p,target.stat().st_mode&0o777);verify(m);os.replace(p,target);written=True;verify(final)
  (report/'source-postimages-hf1.txt').write_text(''.join(f'{h}  {n}\n' for n,h in final.items()))
  (report/'status.json').write_text(json.dumps({'status':'PASS','restored_r44_media_evidence':True,'preimage':R50,'postimage':FINAL},indent=2)+'\n')
 except BaseException:
  if written:target.write_bytes(old)
  for n in ('source-postimages-hf1.txt','status.json'):(report/n).unlink(missing_ok=True)
  raise
 finally:p.unlink(missing_ok=True)
 print('PASS R50 HF1: R44 media evidence restored; 20 final source hashes verified')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('mode',choices=('prepare','restore'))
 for n in ('src','manifest','report','reconciler'):p.add_argument(n,type=pathlib.Path)
 a=p.parse_args();r=load(a.reconciler);(prepare if a.mode=='prepare' else restore)(a.src,a.manifest,a.report,r)
