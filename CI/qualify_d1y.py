#!/usr/bin/env python3
"""Run pinned original, unconnected socket lifecycle guests through the real host."""
import argparse,base64,hashlib,json,re,subprocess,sys,zlib
from pathlib import Path
FIXTURES={
 'ordinal':('77e9607f5142f07a796b58d9bff096e17ce2ce9dcbac78eaa1f9f4a53e279a07','eNrzjapgYGRgYGBhQAUODIRBBRDzye/iY9jCeVZxB6PPWcWQjMxihYKi/PSixFyF5MS8vPwShaRUhaLSPIXMPAUX/2CF3PyUVD0VBoYAVwYGH0Zmhmu8Stkw8x4wMDFyM/IxMDAhOUgAimGuArGB8mxQETZkB0P1MDM4NIIVCkANEEAYBQcKDAwa+DxnwMAgwUA6cAGaK4NHXq8ktaIESH+DOYgJM/CBRiToFaUkliQyMGRDBcDq2DDiyEGvKDUnPxnqVgOoOg4MdU4Mo2AUYAGNb2YAs/9xFpUMlXDh4y0qU4C8cOEMlV4XFZaADCZgavov6qPgwNB5cAcXUHnryRL2xiMgLYcbbcB6dnADhUtfN+6Bay2911CjwsJUeh1IsTKVXsgSzGLKYvovGgE0pvnH/5KygP+iARAjecFGlq7N+g8XAmZ/huaf/0tn/hf1QIg0/jRTB1rTkmEiBHJRCFCGf/uJHfxgKSETBgb+1tT/QCDqApRpPbBTCyixA5S9+F0OQt27gwekGMI+MwqgQEMBkRYSFCDlFzYALLMa8oG4GIiZgZgTiMWBmJBceLBRvLGRXkpOzmheG5RAAFJ3qBhkG5QbdBnMMdhmcMFgNFhGCgAAsABbTw=='),
 'named':('11daddc91ca67eccdc6f25475172d7394ee0f46e8c01d120ce2b0ea67d1e7723','eNrzjapgYGRgYGBhQAUODIRBBRDzye/iY9jCeVZxB6PPWcWQjMxihYKi/PSixFyF5MS8vPwShaRUhaLSPIXMPAUX/2CF3PyUVD0VBoYAVwYGH0ZmBgM+pWyYeQ8YmBi5GfkYGJiQHCQAxTBXgdhAeTaoCBuyg6F6mBkcGsEKBaAGCCCMggMFBgYNfJ4zYGCQYCAduADNlcEjr1eSWlECpL/BHMSEGfhAIxL0ilISSxIZGHZCBcDq2DDiyEGvKDUnPxnqVgOoOg4MdU4Mo2AUYAGNb2YAs/9xFpUMlXDh4y0qU4C8cOEMlV4XFZaADCZgavov6qPgwNB5cAcXUHnryRL2xiMgLYcbbcB6dnADhUtfN+6Bay2911CjwsJUeh1IsTKVXsgSzGLKYvovGgE0pvnH/5KygP+iARAjecFGlq7N+g8XAmZ/huaf/0tn/hf1QIg0/jRTB1rTkmEiBHJRCFCGf/uJHfxgKSETBgb+1tT/QCDqApRpPbBTCyixA5S9+F0OQt27gwekGMI+MwqgQEMBkRbWKUDKL2wgASieB8QNQNwHxHOAeIkCYTlgkgh2dM5JTcwrLYDy3FNLfBKLS1yLivKLICLBJYlFJRD55Jz84tTi/OTsVFApmVGSn1cMpGEC4cFG8cZGeik5OaM5l0pAAFJ3qBhkG5QbdBnMMdhmcMFgNFhGCgAAIKpwmg=='),
}
def main():
 p=argparse.ArgumentParser();p.add_argument('host',type=Path);p.add_argument('out',type=Path);p.add_argument('--headless',action='store_true');a=p.parse_args()
 if (a.headless and sys.platform!='linux') or (not a.headless and sys.platform!='win32'):p.error('host platform mismatch')
 host=a.host.resolve();out=a.out.resolve()
 if not host.is_file() or out.exists():p.error('host required and output must be new')
 out.mkdir(parents=True);result={'backend':'linux-headless' if a.headless else 'windows-warp','cases':{}}
 for scene,(sha,data) in FIXTURES.items():
  b=zlib.decompress(base64.b64decode(data,validate=True))
  if len(b)!=2560 or hashlib.sha256(b).hexdigest()!=sha:raise RuntimeError('fixture digest mismatch')
  guestdir=out/'guests'/scene;guestdir.mkdir(parents=True);guest=guestdir/'guest.exe';guest.write_bytes(b)
  for mode in ('interpreter','cache'):
   run=out/(scene+'-'+mode);run.mkdir();args=[str(host),'--game',str(guest),'--state',str(run/'state'),'--size','128x128']
   if not a.headless:args+=['--warp','--no-audio']
   if mode=='interpreter':args+=['--interpreter']
   console=run/'console.log';rc=125
   with console.open('wb') as f:
    try:rc=subprocess.run(args,cwd=run,stdout=f,stderr=subprocess.STDOUT,timeout=90).returncode
    except (OSError,subprocess.TimeoutExpired) as e:f.write(str(e).encode('utf-8','replace'))
   logpath=console if a.headless else run/'nativefusion-desktop.log';log=logpath.read_text(errors='replace') if logpath.is_file() else ''
   matches=re.findall(r'^NF DESKTOP RESULT status=0 map=0 execution=0 eax=42 insns=(\d+) cached=(\d+)\s*$',log,re.M)
   counts=list(map(int,matches[0])) if len(matches)==1 else [-1,-1]
   ok=rc==0 and counts[0]==64 and (counts[1]==0 if mode=='interpreter' else 0<counts[1]<=64) and 'NAMED GAP' not in log and 'unresolved import' not in log and 'teardown timed out' not in log
   if not a.headless:ok=ok and 'NF DESKTOP HOST_READY hardware=0 warp=1' in log
   result['cases'][scene+'-'+mode]={'pass':ok,'exit':rc,'instructions':counts[0],'cached':counts[1]}
   (out/'RESULT.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
 # Package only test logs/result, never guest bytes, state or installed software.
 import zipfile
 with zipfile.ZipFile(out/'D1Y-winsock-diagnostics.zip','w',zipfile.ZIP_DEFLATED) as z:
  z.write(out/'RESULT.json','RESULT.json')
  for case in result['cases']:
   for name in ('console.log','nativefusion-desktop.log'):
    f=out/case/name
    if f.is_file():z.write(f,case+'/'+name)
 ok=len(result['cases'])==4 and all(c['pass'] for c in result['cases'].values())
 print('D1Y_WINSOCK_PASS' if ok else 'D1Y_WINSOCK_FAIL',result['backend'])
 return 0 if ok else 1
if __name__=='__main__':sys.exit(main())
