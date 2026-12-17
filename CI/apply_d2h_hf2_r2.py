from pathlib import Path
import hashlib, sys
sha = lambda b: hashlib.sha256(b).hexdigest()
def patch(raw):
    assert sha(raw) == 'c54ab452ffb4034b1bcefcf60b4e161f7718e733b1d2ab79e98a0f529004e7e5'
    for old, new in (
        (b"run_dir=out/('lifecycle-'+mode);run_dir.mkdir();guest=run_dir/'guest.exe';", b"run_dir=out/('lifecycle-'+mode);run_dir.mkdir();game_dir=run_dir/'game';game_dir.mkdir();guest=game_dir/'guest.exe';"),
        (b"run_dir=out/'register-blocks-guest';run_dir.mkdir();guest=run_dir/'guest.exe'", b"run_dir=out/'register-blocks-guest';run_dir.mkdir();game_dir=run_dir/'game';game_dir.mkdir();guest=game_dir/'guest.exe'"),
        (b"shutil.copyfile(ROOT/'FIXTURES/file/fixture.bin',run_dir/'fixture.bin')", b"shutil.copyfile(ROOT/'FIXTURES/file/fixture.bin',game_dir/'fixture.bin')"),
    ):
        assert raw.count(old) == 1
        raw = raw.replace(old, new, 1)
    assert sha(raw) == 'f57334b9b02225801cdd7bf93ead04ae9e73e4206b2936c29269c599e565950a'
    compile(raw, 'qualify_desktop.py', 'exec')
    return raw
if __name__ == '__main__':
    root = Path(sys.argv[1]).resolve()
    manifest = root / 'SHA256SUMS'
    raw = manifest.read_bytes()
    assert sha(raw) == '5c446f4c109977fb3bf6daf2c02746b1833d57fe0ae63d57b646d37a06a9cedd'
    rows = {n: h for h, n in (line.split('  ', 1) for line in raw.decode('utf-8').splitlines())}
    assert len(rows) == 723
    for n, h in rows.items():
        p = root / n
        assert p.is_file() and not p.is_symlink() and sha(p.read_bytes()) == h, n
    name = 'TOOLS/qualify_desktop.py'
    data = patch((root / name).read_bytes())
    rows[name] = sha(data)
    post = ''.join(f'{h}  {n}\n' for n, h in sorted(rows.items())).encode('utf-8')
    assert sha(post) == '99ebbbab8652ffb0f8d524b77cd55571bdb9b7c2565103228f2c2d217bf88149'
    (root / name).write_bytes(data)
    manifest.write_bytes(post)
    for n, h in rows.items():
        assert sha((root / n).read_bytes()) == h, n
    print('D2H_HF2_R2_PATH_PASS', len(rows), 'pins; qualification paths only')
