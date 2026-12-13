#!/usr/bin/env python3
"""Update historical native fixtures to the actual nine-parameter Windows ABI."""
from pathlib import Path
import sys
root=Path(sys.argv[1])
def patch(rel, pairs):
 p=root/rel; s=p.read_text()
 for old,new in pairs:
  assert s.count(old)==1, f'{rel}: unexpected anchor {old}'
  s=s.replace(old,new,1)
 p.write_text(s)
patch('tests/test_wave1.cpp', [
 ('using RegCreate_t  = int(TRT_GUEST_ABI*)(u64, const u16*, u32, void*, u32, u32, void**, u32*);', 'using RegCreate_t  = int(TRT_GUEST_ABI*)(u64, const u16*, u32, void*, u32, u32, void*, void**, u32*);'),
 ('pRegCreate(0x80000001ULL, w_reg_sub, 0, nullptr, 0, 0x20006u, &hk1, nullptr)', 'pRegCreate(0x80000001ULL, w_reg_sub, 0, nullptr, 0, 0x20006u, nullptr, &hk1, nullptr)'),
 ('pRegCreate(0x80000001ULL, w_reg_leaf, 0, nullptr, 0, 0x20006u, &hk2, nullptr)', 'pRegCreate(0x80000001ULL, w_reg_leaf, 0, nullptr, 0, 0x20006u, nullptr, &hk2, nullptr)')])
patch('tests/test_telemetry_fixes.cpp', [
 ('auto create = resolve_fn<int(TRT_STDCALL*)(u64, const u16*, u32, void*, u32, u32, void**, u32*)>(', 'auto create = resolve_fn<int(TRT_STDCALL*)(u64, const u16*, u32, void*, u32, u32, void*, void**, u32*)>('),
 ('create(0x80000001u, key_name, 0, nullptr, 0, 2, &key, nullptr)', 'create(0x80000001u, key_name, 0, nullptr, 0, 2, nullptr, &key, nullptr)')])
print('PASS: historical registry fixtures use 9 arguments; original assertions preserved')
