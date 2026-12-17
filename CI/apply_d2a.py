#!/usr/bin/env python3
"""D2A-R1 source-only overlay. Apply after the pinned D1ZA-R2 installer.
The embedded compressed transport contains seven reviewed text patches and
four original synthetic test assets. No commercial content, credentials, or UWP.
The original D1ZA and MojoShader manifests are verified before any change.
"""
import base64, hashlib, json, pathlib, sys, zlib
from pathlib import Path
PAYLOAD = """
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
"""

DATA=json.loads(zlib.decompress(base64.b64decode(''.join(PAYLOAD.split()),validate=True)))
def sha(b):return hashlib.sha256(b).hexdigest()
def manifest(root,raw,count):
 rows={n:h for h,n in (s.split('  ',1) for s in raw.decode('utf-8').splitlines())}
 if len(rows)!=count:raise RuntimeError('inventory mismatch')
 for n,h in rows.items():
  p=root/n
  if not p.is_file() or p.is_symlink() or sha(p.read_bytes())!=h:raise RuntimeError('source pin mismatch: '+n)
 return rows
def encode(rows):return ''.join(f'{h}  {n}\n' for n,h in rows.items()).encode('utf-8')
def once(t,a,b):
 if t.count(a)!=1:raise RuntimeError('D2A adapter anchor mismatch: '+a[:120])
 return t.replace(a,b,1)
def patched_manifest(raw):
 rows={n:h for h,n in (s.split('  ',1) for s in raw.decode().splitlines())}
 for n,v in DATA['files'].items():
  if n in rows:
   if rows[n]!=v['before']:raise RuntimeError('manifest preimage mismatch: '+n)
   rows[n]=v['after']
 return encode(rows)
def apply_prepared(root,package):
 raw=(root/'desktop-source.sha256').read_bytes();mojo=(package/'REPORT/mojoshader.sha256').read_bytes()
 if sha(raw)!=DATA['prepared_before'] or sha(mojo)!=DATA['mojo_before']:raise RuntimeError('D2A requires exact R2 prepared source/dependency manifests')
 manifest(root,raw,557);manifest(root,mojo,44)
 staged={}
 for n,v in DATA['files'].items():
  b=(root/n).read_bytes()
  if sha(b)!=v['before']:raise RuntimeError('D2A preimage mismatch: '+n)
  lines=b.decode('utf-8').splitlines(keepends=True)
  for i,j,s in reversed(v['edits']):lines[i:j]=[s]
  b=''.join(lines).encode('utf-8')
  if sha(b)!=v['after']:raise RuntimeError('D2A postimage mismatch: '+n)
  staged[n]=b
 srcpost=patched_manifest(raw);mojopost=patched_manifest(mojo)
 if sha(srcpost)!=DATA['prepared_after'] or sha(mojopost)!=DATA['mojo_after'] or mojopost!=(package/'REPORT/d2a-mojo-post.sha256').read_bytes():raise RuntimeError('D2A post manifest mismatch')
 for n,b in staged.items():(root/n).write_bytes(b)
 (root/'desktop-source.sha256').write_bytes(srcpost)
 manifest(root,srcpost,557);manifest(root,mojopost,44)
 print('D2A_PREPARED_PASS 557 runtime + 44 dependency pins; 7 reviewed modifications')
def install(root):
 m=root/'SHA256SUMS';raw=m.read_bytes()
 # WindowsPath sorts the seven D1Z overlay entries case-insensitively.
 # Accept only the independently reconstructed exact Windows ordering, then
 # verify all 656 original file hashes before using canonical POSIX order.
 if sha(raw)== '18f715150ec720769eb1ee6a7db631ef726a27b70b57159b5c1d9768f316194b':
  manifest(root,raw,656)
  lines=raw.decode('utf-8').splitlines(keepends=True)
  raw=''.join(lines[:-7]+sorted(lines[-7:],key=lambda line:line.split('  ',1)[1])).encode('utf-8')
 if sha(raw)!=DATA['package_before']:raise RuntimeError('D2A requires exact D1ZA-R2 package')
 rows=manifest(root,raw,656)
 if (root/'D2A_OVERLAY').exists():raise RuntimeError('D2A overlay already present')
 mojo=(root/'REPORT/mojoshader.sha256').read_bytes()
 if sha(mojo)!=DATA['mojo_before']:raise RuntimeError('D2A dependency pin mismatch')
 mojopost=patched_manifest(mojo)
 if sha(mojopost)!=DATA['mojo_after']:raise RuntimeError('D2A dependency postimage mismatch')
 prep=(root/'TOOLS/prepare_sources.py').read_text(encoding='utf-8')
 # Historical text writes were platform-dependent. Generate the same LF bytes
 # on every host before D1Z and D2A check their exact source preimages.
 if prep.count('p.write_text(s)')!=5:raise RuntimeError('D2A newline adapter anchor mismatch')
 prep=prep.replace('p.write_text(s)',"p.write_bytes(s.encode('utf-8'))")
 # A UTF-8 write is only deterministic if the input is decoded as UTF-8 too.
 if prep.count('.read_text()')!=7:raise RuntimeError('D2A encoding adapter anchor mismatch')
 prep=prep.replace('.read_text()',".read_text(encoding='utf-8')")
 prep=once(prep,"(out/'desktop-source.sha256').write_text(''.join(rows))","(out/'desktop-source.sha256').write_bytes(''.join(rows).encode('utf-8'))")
 prep=once(prep," import subprocess,sys;subprocess.run([sys.executable,'-B',ROOT/'D1Z_OVERLAY/apply_prepared.py',out],check=True)"," import subprocess,sys;subprocess.run([sys.executable,'-B',ROOT/'D1Z_OVERLAY/apply_prepared.py',out],check=True)\n subprocess.run([sys.executable,'-B',ROOT/'D2A_OVERLAY/apply_d2a.py','--prepared',out],check=True)")
 check=(root/'TOOLS/check_prepared.py').read_text(encoding='utf-8')
 check=once(check,'import sys','import sys,hashlib')
 check=once(check,"p=Path(sys.argv[1]).resolve();verify(p,p/'desktop-source.sha256');verify(p,Path(__file__).resolve().parents[1]/'REPORT/mojoshader.sha256');print('PASS: prepared source and dependency manifest')",f"p=Path(sys.argv[1]).resolve();report=Path(__file__).resolve().parents[1]/'REPORT/d2a-mojo-post.sha256'\nif hashlib.sha256((p/'desktop-source.sha256').read_bytes()).hexdigest()!='{DATA['prepared_after']}' or hashlib.sha256(report.read_bytes()).hexdigest()!='{DATA['mojo_after']}':raise RuntimeError('D2A prepared manifest mismatch')\nverify(p,p/'desktop-source.sha256');verify(p,report);print('PASS: D2A prepared source and dependency manifest')")
 cmake=(root/'CMakeLists.txt').read_text(encoding='utf-8')
 cmake+='''\n# D2A independent synthetic shader translation + WARP pixel gate.\nadd_executable(NF-D2A-ShaderGate D2A_OVERLAY/test_d2a_shaders.cpp)\nset_target_properties(NF-D2A-ShaderGate PROPERTIES CXX_STANDARD 20 CXX_STANDARD_REQUIRED ON MSVC_RUNTIME_LIBRARY MultiThreaded)\ntarget_compile_definitions(NF-D2A-ShaderGate PRIVATE NOMINMAX WIN32_LEAN_AND_MEAN MOJOSHADER_NO_VERSION_INCLUDE)\ntarget_compile_options(NF-D2A-ShaderGate PRIVATE /O2 /EHsc /utf-8)\ntarget_include_directories(NF-D2A-ShaderGate PRIVATE "${NF_SOURCE}/third_party/mojoshader")\ntarget_link_libraries(NF-D2A-ShaderGate PRIVATE nf_runtime d3d11 dxgi d3dcompiler)\n'''
 writes={'TOOLS/prepare_sources.py':prep.encode(),'TOOLS/check_prepared.py':check.encode(),'CMakeLists.txt':cmake.encode(),'REPORT/d2a-mojo-post.sha256':mojopost,'D2A_OVERLAY/apply_d2a.py':Path(__file__).read_bytes()}
 for n,s in DATA['assets'].items():writes['D2A_OVERLAY/'+n]=base64.b64decode(s,validate=True)
 # HF3: fix standalone WARP vertex/pixel signature linkage, preserving all expected pixels.
 n='D2A_OVERLAY/test_d2a_shaders.cpp'
 if sha(writes[n])!='c15f6d12c81c871cc527eda3640474edd071c6dc0354686aea27002c4830f5f7':raise RuntimeError('HF3 original shader gate mismatch')
 gate=writes[n].decode('utf-8')
 gate=once(gate,"#include <d3dcompiler.h>","#include <d3dcompiler.h>\n#include <d3d11shader.h>")
 gate=once(gate," void pixel(ID3D11PixelShader* ps,uint32_t expect)"," // This is a translator pixel gate, not a commercial VS/PS pair. The\n // previous shared fullscreen VS exposed both TEXCOORD0 and TEXCOORD1;\n // a PS with only TEXCOORD1 can use a different physical register.\n static ComPtr<ID3D11ShaderReflection> reflection(ID3DBlob* b){\n  ComPtr<ID3D11ShaderReflection> r;\n  require(SUCCEEDED(D3DReflect(b->GetBufferPointer(),b->GetBufferSize(),__uuidof(ID3D11ShaderReflection),reinterpret_cast<void**>(r.GetAddressOf())))&&r,\"shader reflection\");return r;\n }\n void link(ID3DBlob* pixel,int coord,const char* name){\n  auto pr=reflection(pixel);D3D11_SHADER_DESC pd{};require(SUCCEEDED(pr->GetDesc(&pd)),\"PS signature desc\");\n  require(pd.InputParameters==unsigned(coord>=0?1:0),\"PS input count\");\n  if(coord<0){ctx->VSSetShader(vs.Get(),nullptr,0);return;}\n  D3D11_SIGNATURE_PARAMETER_DESC in{};require(SUCCEEDED(pr->GetInputParameterDesc(0,&in)),\"PS input desc\");\n  require(_stricmp(in.SemanticName,\"TEXCOORD\")==0&&in.SemanticIndex==unsigned(coord)&&in.ComponentType==D3D_REGISTER_COMPONENT_FLOAT32,\"PS semantic identity\");\n  require(coord==0||coord==1,\"fixture coordinate range\");\n  const std::string uv=\"float4 uv:TEXCOORD\"+std::to_string(coord)+\";\";\n  const std::string pos=\"float4 p:SV_Position;\";\n  const std::string body=std::string(\"};Out main(uint id:SV_VertexID){Out o;o.p=float4(id==2?3:-1,id==1?3:-1,0,1);o.uv=\")+(coord==0?\"float4(.25,.25,.5,1)\":\"float4(.75,.75,.25,1)\")+\";return o;}\";\n  for(int order=0;order<2;++order){\n   const std::string code=\"struct Out {\"+(order==0?pos+uv:uv+pos)+body;\n   auto b=compile(code.data(),code.size(),\"vs_4_0\");auto vr=reflection(b.Get());D3D11_SHADER_DESC vd{};require(SUCCEEDED(vr->GetDesc(&vd)),\"VS signature desc\");\n   bool matched=false;for(UINT i=0;i<vd.OutputParameters;++i){D3D11_SIGNATURE_PARAMETER_DESC out{};require(SUCCEEDED(vr->GetOutputParameterDesc(i,&out)),\"VS output desc\");\n    if(_stricmp(out.SemanticName,in.SemanticName)==0&&out.SemanticIndex==in.SemanticIndex&&out.Register==in.Register&&out.ComponentType==in.ComponentType&&(out.Mask&in.Mask)==in.Mask){matched=true;break;}}\n   if(!matched)continue;\n   ComPtr<ID3D11VertexShader> linked;require(SUCCEEDED(dev->CreateVertexShader(b->GetBufferPointer(),b->GetBufferSize(),nullptr,linked.GetAddressOf())),\"linked fixture VS\");\n   ctx->VSSetShader(linked.Get(),nullptr,0);std::printf(\"D2A LINK_PASS case=%s TEXCOORD%u register=%u order=%d\\n\",name,in.SemanticIndex,in.Register,order);return;\n  }\n  require(false,\"VS/PS signature register linkage\");\n }\n void pixel(ID3D11PixelShader* ps,uint32_t expect)")
 gate=once(gate,"warp.pixel(ps.Get(),expected[index]);","warp.link(bytecode.Get(),s.coord,s.name);warp.pixel(ps.Get(),expected[index]);")
 writes[n]=gate.encode('utf-8')
 if sha(writes[n])!='e1adc45b6bb14a80fee24ed75e3f2986028027f3c3652af157d6882ab26440c2':raise RuntimeError('HF3 shader gate postimage mismatch')
 for n,b in writes.items():
  p=root/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);rows[n]=sha(b)
 m.write_bytes(encode(rows));manifest(root,m.read_bytes(),len(rows))
 print('D2A_PACKAGE_PASS',len(rows),'pins; R2 baseline intact; Windows qualification required')
if __name__=='__main__':
 if len(sys.argv)==2:install(Path(sys.argv[1]).resolve())
 elif len(sys.argv)==3 and sys.argv[1]=='--prepared':apply_prepared(Path(sys.argv[2]).resolve(),Path(__file__).resolve().parents[1])
 else:raise SystemExit('usage: apply_d2a.py package OR --prepared prepared (installed copy)')
