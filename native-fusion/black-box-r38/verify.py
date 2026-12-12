#!/usr/bin/env python3
"""Validate the SDK probe PE32+ x64 GUI AppContainer executable."""
import argparse, struct, sys
from pathlib import Path

def check_pe(data):
    if len(data)<64 or data[:2]!=b'MZ': raise ValueError('Invalid DOS header')
    pe=struct.unpack_from('<I',data,0x3c)[0]
    if pe+24+72>len(data) or data[pe:pe+4]!=b'PE\0\0': raise ValueError('Invalid PE header')
    machine, sections, _,_,_, opt_size, characteristics=struct.unpack_from('<HHIIIHH',data,pe+4)
    opt=pe+24
    if machine!=0x8664 or not sections or opt_size<72 or opt+opt_size>len(data) or struct.unpack_from('<H',data,opt)[0]!=0x20b: raise ValueError('Not a PE32+ x64 executable')
    if not characteristics&2 or characteristics&0x2000: raise ValueError('Not executable or marked DLL')
    subsystem,dllchars=struct.unpack_from('<HH',data,opt+68)
    if subsystem!=2 or not dllchars&0x1000: raise ValueError('Not a GUI AppContainer executable')
    print('PE32+ x64 / GUI / APPCONTAINER: OK')

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--pe', required=True, type=Path)
    a = p.parse_args()
    try:
        check_pe(a.pe.read_bytes())
    except Exception as e:
        print('VERIFY ERROR:', e, file=sys.stderr)
        sys.exit(1)
