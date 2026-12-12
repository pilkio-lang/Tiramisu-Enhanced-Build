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
print('PASS: consistent int-returning audio sink across all six files')
