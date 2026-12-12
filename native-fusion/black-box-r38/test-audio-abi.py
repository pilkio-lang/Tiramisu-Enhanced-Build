#!/usr/bin/env python3
"""Exercise the actual callbacks exported by both freshly linked Linux bridges."""
import ctypes as c
import sys
from pathlib import Path
T=c.CFUNCTYPE(c.c_int,c.c_void_p,c.c_uint32,c.c_uint32,c.c_uint32,c.c_uint32,c.c_void_p)
for name in ['libfmod-real.so','libcsteamworks-real.so']:
 d=c.CDLL(str((Path(sys.argv[1]) / name).resolve()))
 d.trt_audio_set_hooks.argtypes=[T,c.c_void_p];d.trt_audio_set_hooks.restype=None
 d.trt_audio_get_hooks.argtypes=[c.POINTER(T),c.POINTER(c.c_void_p)];d.trt_audio_get_hooks.restype=None
 cb=T(lambda pcm,n,rate,ch,bps,user: 73 if (n,rate,ch,bps,user)==(8,48000,2,2,1234) else -1)
 d.trt_audio_set_hooks(cb,c.c_void_p(1234));got=T();user=c.c_void_p()
 d.trt_audio_get_hooks(c.byref(got),c.byref(user))
 assert c.cast(got,c.c_void_p).value==c.cast(cb,c.c_void_p).value and user.value==1234
 assert got(None,8,48000,2,2,user)==73
 d.trt_audio_set_hooks(T(),None);d.trt_audio_get_hooks(c.byref(got),c.byref(user))
 assert not got and user.value is None
 print('PASS audio callback return + user + reset:',name)
