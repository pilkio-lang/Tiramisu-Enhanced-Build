#!/usr/bin/env python3
from pathlib import Path
import sys
root=Path(sys.argv[1])/'src/trt'
def edit(name,pairs):
 p=root/name;s=p.read_text()
 for old,new in pairs:
  if s.count(old)!=1: raise SystemExit(f'Unexpected anchor: {name}: {old}')
  s=s.replace(old,new,1)
 p.write_text(s)
edit('bridge_audio.h',[('void trt_audio_get_hooks(void (**submit)', 'void trt_audio_get_hooks(int (**submit)')])
edit('bridge_audio.cpp',[('void trt_audio_get_hooks(void (**submit)', 'void trt_audio_get_hooks(int (**submit)'),('(void (*)(const void*, u32, u32, u32, u32, void*))g_hooks.submit','g_hooks.submit')])
edit('bridge_dsound.cpp',[('void (*fn)(const void*, u32, u32, u32, u32, void*) = nullptr;','int (*fn)(const void*, u32, u32, u32, u32, void*) = nullptr;'),('(int (*)(const void*, u32, u32, u32, u32, void*))fn','fn')])
edit('bridge_openal.cpp',[('void (*g_submit)(const void*, u32, u32, u32, u32, void*)','int (*g_submit)(const void*, u32, u32, u32, u32, void*)'),('void trt_audio_get_hooks(void (**submit)','void trt_audio_get_hooks(int (**submit)')])
for name in ['bridge_winmm.cpp','bridge_wasapi.cpp']:
 edit(name,[('void (*submit)(const void*, u32, u32, u32, u32, void*)','int (*submit)(const void*, u32, u32, u32, u32, void*)')])
edit('../../third_party/mono-bridges/mono_dllmap_shim.cpp',[
 ('void trt_audio_get_hooks(void (**submit)', 'void trt_audio_get_hooks(int (**submit)'),
 ('''  // NOTE: bridge_audio.h declares get_hooks with a void-returning fn
  // pointer but set_hooks with an int-returning one. Cast to match the
  // declared out-param type; the return value is ignored by callers.
  if (submit)
    *submit = (void (*)(const void*, u32, u32, u32, u32, void*))g_single_hook;''', '  if (submit) *submit = g_single_hook;')])
for base in [root, root.parent.parent/'third_party/mono-bridges']:
 for p in base.rglob('*'):
  if p.suffix in ('.h','.cpp','.c') and 'trt_audio_get_hooks(void (**submit)' in p.read_text(errors='replace'):
   raise SystemExit('Inconsistent callback declaration remains: '+str(p))
print('PASS: consistent int-returning audio sink across seven files, including Mono shim')
