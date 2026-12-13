#!/usr/bin/env python3
"""Additional final identity and byte-for-byte payload checks."""
import hashlib, sys, zipfile, xml.etree.ElementTree as ET
from pathlib import Path
from toolchain.verify import check_pe
p,layout=Path(sys.argv[1]),Path(sys.argv[2])
def digest(f):
 h=hashlib.sha256()
 for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
 return h.digest()
with zipfile.ZipFile(p) as z:
 names={n.replace('\\','/'):n for n in z.namelist()}
 if len(names)!=len(z.namelist()) or z.testzip() is not None: raise SystemExit('Invalid or duplicate archive members')
 root=ET.fromstring(z.read(names['AppxManifest.xml']))
 identity=root.find('{*}Identity'); app=root.find('{*}Applications/{*}Application')
 for k,v in {'Name':'NativeFusion.BlackBoxCollection','Publisher':'CN=NativeFusionDev','Version':'0.1.11.0','ProcessorArchitecture':'x64'}.items():
  if identity is None or identity.get(k)!=v: raise SystemExit('Unexpected identity: '+k)
 if any((n.text or '').strip().lower() in ('.exe','.dll') for n in root.findall('.//{*}FileType')): raise SystemExit('Reserved file type association')
 if app is None or app.get('Executable')!='tiramisu.exe' or app.get('EntryPoint')!='tiramisu.App': raise SystemExit('Wrong entry point')
 for n in ['AppxSignature.p7x','AppxBlockMap.xml','[Content_Types].xml']:
  if n not in names or not z.getinfo(names[n]).file_size: raise SystemExit('Missing package member: '+n)
 check_pe(z.read(names['tiramisu.exe']))
 required=['tiramisu.exe','guest_hello.exe','mono/4.5/mscorlib.dll','etc/mono/config','fna/Microsoft.Xna.Framework.dll','fna/Microsoft.Xna.Framework.Game.dll','fna/Microsoft.Xna.Framework.Graphics.dll','fna/Microsoft.Xna.Framework.dll.config','Assets/StoreLogo.png','Assets/Square150x150Logo.png','Assets/Square44x44Logo.png','Assets/SplashScreen.png']
 required += [f.relative_to(layout).as_posix() for f in (layout/'NFCollectionArt').rglob('*') if f.is_file()]
 if not any(n.startswith('NFCollectionArt/') for n in required): raise SystemExit('Collection art missing')
 for n in required:
  if n not in names or not (layout/n).is_file() or not z.getinfo(names[n]).file_size: raise SystemExit('Missing/empty payload: '+n)
  with (layout/n).open('rb') as a,z.open(names[n]) as b:
   if digest(a)!=digest(b): raise SystemExit('Payload differs: '+n)
 print('PASS: separate identity, PE64 AppContainer and',len(required),'staged package members verified')
