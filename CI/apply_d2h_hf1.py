from pathlib import Path
import hashlib, sys
sha = lambda b: hashlib.sha256(b).hexdigest()
root = Path(sys.argv[1]).resolve()
manifest = root / 'SHA256SUMS'
raw = manifest.read_bytes()
assert sha(raw) == '6dd349ab8430dc140b45c99e00f8eb23558537e7c3475787bf77c0d81634f4b1'
rows = {n: h for h, n in (line.split('  ', 1) for line in raw.decode('utf-8').splitlines())}
assert len(rows) == 711
for n, h in rows.items():
    p = root / n
    assert p.is_file() and not p.is_symlink() and sha(p.read_bytes()) == h, n
changes = {
    'D2H_OVERLAY/binding_warp.inc': ('654ef2ac853e61d24f5bba3d65fd21ec96b4dd1bbc80a5be4ffee705334e0df2', b'd3d9_viewport small{8,8,112,112,0,1};h.set_viewport(&small,h.user);', b'd3d9_viewport reduced_vp{8,8,112,112,0,1};h.set_viewport(&reduced_vp,h.user);'),
    'D2H_OVERLAY/phase5/windows_sinks.cpp': ('b4b52d53a4bc0008f037daa96f7604deea2fe9725bc2d5dab195ff26380f2f83', b'extern "C" void trt_telemetry_gfx_shader_fail(void) {}', b'extern "C" void trt_telemetry_gfx_shader_fail(void) {}\nextern "C" void trt_video_sample_log(void) {}'),
}
for n, (h, old, new) in changes.items():
    p = root / n
    data = p.read_bytes()
    assert rows[n] == h and sha(data) == h and data.count(old) == 1, n
    data = data.replace(old, new, 1)
    p.write_bytes(data)
    rows[n] = sha(data)
manifest.write_bytes(''.join(f'{h}  {n}\n' for n, h in sorted(rows.items())).encode('utf-8'))
for n, h in rows.items():
    assert sha((root / n).read_bytes()) == h, n
print('D2H_HF1_PACKAGE_PASS', len(rows), 'pins; 2 qualification-only files')
