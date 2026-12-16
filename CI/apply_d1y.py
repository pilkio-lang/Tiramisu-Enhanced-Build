#!/usr/bin/env python3
"""D1Y: scoped Desktop Winsock scalar fallback; preserve the historical source tree."""
import hashlib,json,sys
from pathlib import Path
root=Path(sys.argv[1]).resolve()
def sha(b):return hashlib.sha256(b).hexdigest()
m=root/'SHA256SUMS';raw=m.read_bytes()
if sha(raw)!='789931eb490a515b7d43444780ed0be180e745767ff1d8ced2368c71089fd73e':raise SystemExit('D1Y requires exact HF4a manifest')
rows={n:h for h,n in (l.split('  ',1) for l in raw.decode('utf-8').splitlines())}
assert len(rows)==649
for n,h in rows.items():
 p=root/n
 if not p.is_file() or p.is_symlink() or sha(p.read_bytes())!=h:raise SystemExit('D1Y source mismatch: '+n)
n='TOOLS/prepare_sources.py';p=root/n;b=p.read_bytes()
if sha(b)!='d717e33869c4fcb4a9177de7276e2d2f48ac8c053ef5ccd4b0aa8c074d41024e':raise SystemExit('D1Y adapter mismatch')
def once(s,a,z):
 if s.count(a)!=1:raise SystemExit('D1Y anchor mismatch: '+repr(a[:100]))
 return s.replace(a,z,1)
addition=b' # D1Y: Desktop-only lifecycle/scalar Winsock fallback, preserving complex ABI gaps.\n p=out/\'src/trt/bridge_ws2.cpp\';s=p.read_text(encoding=\'utf-8\')\n s=once(s,\'extern "C" int trt_bridge_register_ws2(void) {\',\'extern "C" int trt_bridge_register_ws2(void) {\\n#if defined(NF_DESKTOP_NATIVE_ONLY)\\n  // No host system loader in the native-only Desktop lab. Register only\\n  // the existing scalar/lifecycle exports and their documented ordinals.\\n  // Do not forward fd_set, WSABUF, OVERLAPPED or pointer-returning APIs.\\n  const trt_named_fn safe[] = {\\n    {"socket",(void*)&ws2_socket},{"#23",(void*)&ws2_socket},\\n    {"closesocket",(void*)&ws2_closesocket},{"#3",(void*)&ws2_closesocket},\\n    {"WSAStartup",(void*)&ws2_WSAStartup},{"#115",(void*)&ws2_WSAStartup},\\n    {"WSACleanup",(void*)&ws2_WSACleanup},{"#116",(void*)&ws2_WSACleanup},\\n    {"WSAGetLastError",(void*)&ws2_WSAGetLastError},{"#111",(void*)&ws2_WSAGetLastError},\\n    {"WSASetLastError",(void*)&ws2_WSASetLastError},{"#112",(void*)&ws2_WSASetLastError},\\n    {"htons",(void*)&ws2_htons},{"#9",(void*)&ws2_htons},\\n    {"ntohs",(void*)&ws2_ntohs},{"#15",(void*)&ws2_ntohs},\\n    {"htonl",(void*)&ws2_htonl},{"#8",(void*)&ws2_htonl},\\n    {"ntohl",(void*)&ws2_ntohl},{"#14",(void*)&ws2_ntohl},\\n  };\\n  trt_module_register("ws2_32.dll", TRT_ROUTE_SYSTEM, safe, int(sizeof(safe)/sizeof(safe[0])));\\n#endif\')\n s=once(s,\'  return (u64)::socket(af, type, p);\',\'  const SOCKET result = ::socket(af, type, p);\\n#if defined(NF_DESKTOP_NATIVE_ONLY)\\n  // A PE32 handle must not silently truncate a native 64-bit SOCKET.\\n  if (result != INVALID_SOCKET && (u64)result >= 0xffffffffULL) {\\n    ::closesocket(result);\\n    ::WSASetLastError(WSAENOBUFS);\\n    return ~(u64)0;\\n  }\\n#endif\\n  return (u64)result;\')\n p.write_bytes(s.encode(\'utf-8\'))\n'
b=once(b,b' rows=[];modified=[];original=',addition+b' rows=[];modified=[];original=')
b=once(b,b"'src/trt/bridge_vulkan.cpp'},modified",b"'src/trt/bridge_vulkan.cpp','src/trt/bridge_ws2.cpp'},modified")
b=once(b,b'eight scoped Desktop adaptations, 547 unchanged',b'nine scoped Desktop adaptations, 546 unchanged')
receipt={'before':rows[n],'after':sha(b)};p.write_bytes(b);rows[n]=sha(b)
m.write_bytes(''.join(f'{h}  {n}\n' for n,h in rows.items()).encode('utf-8'))
for n,h in rows.items():
 if sha((root/n).read_bytes())!=h:raise SystemExit('D1Y postimage mismatch: '+n)
print(json.dumps({'status':'PASS','unchanged':648,'changed':{'TOOLS/prepare_sources.py':receipt},'original_runtime_sources_changed':0},indent=2))
