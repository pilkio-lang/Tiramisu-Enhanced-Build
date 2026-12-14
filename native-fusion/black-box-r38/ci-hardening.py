#!/usr/bin/env python3
"""Restore staged CI gates from Enhanced without changing R38 engine patches."""
from pathlib import Path
import sys
p=Path(sys.argv[1]);s=p.read_text()
def once(old,new):
 global s
 if s.count(old)!=1: raise SystemExit('Unexpected build anchor: '+old)
 s=s.replace(old,new,1)
once('phase=toolchain\n', '''python3 "$ROOT/restore-source-links.py" "$BASE" "$WORK/source"
python3 "$ROOT/fix-audio-abi.py" "$SRC"
python3 "$ROOT/fix-path-test.py" "$SRC"
python3 "$ROOT/fix-format-test.py" "$SRC"
python3 "$ROOT/fix-winmm-timing-test.py" "$SRC"
python3 "$ROOT/fix-console-budget.py" "$SRC"
python3 "$ROOT/standalone.py" "$SRC"
python3 "$ROOT/fix-display-modes.py" "$SRC"
python3 "$ROOT/fix-runtime-parity.py" "$SRC"
python3 "$ROOT/fix-uwp-parity.py" "$SRC"
python3 "$ROOT/fix-first-draw.py" "$SRC"
python3 "$ROOT/fix-lab-reunion.py" "$SRC"
python3 "$ROOT/fix-progress.py" "$SRC"
python3 "$ROOT/fix-r42-frontend.py" "$SRC"
python3 "$ROOT/fix-r43-events.py" "$SRC"
python3 "$ROOT/fix-r44.py" "$SRC"
python3 "$ROOT/fix-r44-qualification.py" "$SRC"
python3 "$ROOT/fix-r44-media-io.py" "$SRC"
python3 "$ROOT/fix-r44-duplicate-handle.py" "$SRC"
python3 "$ROOT/fix-r44-stdio-coherence.py" "$SRC"
python3 "$ROOT/fix-r44-profile-evidence.py" "$SRC"
python3 "$ROOT/fix-r44-final.py" "$SRC"
python3 "$ROOT/fix-r44-test-abi.py" "$SRC"
python3 "$ROOT/fix-r45.py" "$SRC"
bash "$ROOT/r46-candidate/apply.sh" "$SRC" 2>&1 | tee "$REPORT/r46-apply.log"
python3 - "$SRC" <<'NF_R46_HF1'
from pathlib import Path
import sys
p=Path(sys.argv[1])/'tests/test_x86_exec.cpp'
s=p.read_text()
def replace(old,new):
 global s
 if s.count(old)!=1: raise SystemExit('R46 HF1: unexpected fixture anchor: '+old)
 s=s.replace(old,new,1)
replace('        CHECK(x86_guest_blocksize(&ctx, p) == 104,'+chr(10)+'              "blocksize reports the 8-byte-aligned size");', '        CHECK(x86_guest_blocksize(&ctx, p) == 100,'+chr(10)+'              "blocksize reports requested bytes independently of 8-byte alignment");')
replace('uint32_t hb = call1("kernel32", "HeapAlloc", 1u /*heap*/, 0x8u /*ZERO*/, 32u, 0u);','uint32_t hb = call1("kernel32", "HeapAlloc", 1u /*heap*/, 0x8u /*ZERO*/, 33u, 0u);')
anchor='        CHECK(x86_mem_read32(&ctx, hb) == 0, "HEAP_ZERO_MEMORY honours the flag");'
replace(anchor,anchor+chr(10)+'        CHECK(call1("kernel32", "HeapSize", 1u, 0u, hb, 0u) == 33u,'+chr(10)+'              "HeapSize reports the requested unaligned size");')
p.write_text(s)
print('PASS: R46 HF1 historical heap fixture aligned with requested-size contract; alignment assertion retained; HeapSize assertion added')
NF_R46_HF1
python3 - "$SRC" <<'NF_R46_HF2'
from pathlib import Path
import sys
root=Path(sys.argv[1]); p=root/'src/guest/guest_dsound.c'; s=p.read_text(); t=root/'tests/test_dsound.cpp'; h=t.read_text()
def replace(s,old,new):
 if s.count(old)!=1: raise SystemExit('HF2 unexpected anchor: '+old[:100])
 return s.replace(old,new,1)
s=replace(s,'//   0x02 GetCaps sane (stereo 16-bit secondary)','//   0x02 GetCaps validates full DSCAPS and software-device capabilities')
s=replace(s,chr(10).join("""    u32 caps[8];
    for (u32 i = 0; i < 8; ++i) caps[i] = 0;
    caps[0] = 32;  // dwSize
    const u32 hr = ((u32 GSTD (*)(void*, void*))vmethod(ds, 4))(ds, caps);
    if (hr == 0 && (caps[1] & 0x00000200) /* SECONDARYSTEREO */)
      bits |= 0x02u;""".splitlines()),"""    u32 caps[26]; // 24 DWORD DSCAPS plus two guard words
    u32 GSTD (*getcaps)(void*, void*) = (u32 GSTD (*)(void*, void*))vmethod(ds, 4);
    for (u32 i = 0; i < 26; ++i) caps[i] = 0xa5a5a5a5u;
    caps[0] = 32; // invalid old fixture size, must fail without writing
    const u32 invalid = getcaps(ds, caps);
    u32 untouched = caps[0] == 32;
    for (u32 i = 1; i < 26; ++i) untouched &= caps[i] == 0xa5a5a5a5u;
    caps[0] = 96; // sizeof(DSCAPS) on both PE32 and PE64
    const u32 hr = getcaps(ds, caps);
    u32 software = (caps[1] & 0x1fu) == 0x1fu && (caps[1] & 0xf00u) == 0;
    for (u32 i = 5; i < 24; ++i) software &= caps[i] == 0;
    if (invalid == 0x80070057u && untouched && hr == 0 && caps[0] == 96 &&
        software && caps[2] == 100 && caps[3] == 100000 && caps[4] == 1 &&
        caps[24] == 0xa5a5a5a5u && caps[25] == 0xa5a5a5a5u)
      bits |= 0x02u;""")
s=replace(s,"""    u32 sz = 18;
    const u32 hr = ((u32 GSTD (*)(void*, void*, u32*))vmethod(buf, 5))
                       (buf, gf, &sz);""","""    u32 sz = 0;
    const u32 hr = ((u32 GSTD (*)(void*, void*, u32, u32*))vmethod(buf, 5))
                       (buf, gf, 18, &sz);""")
h=replace(h,'GetCaps sane (stereo secondary)','GetCaps full DSCAPS, software capabilities, invalid-size rejection and guards')
p.write_text(s);t.write_text(h)
print('PASS: HF2 PE64 DirectSound fixture uses the real DSCAPS and GetFormat ABI; stronger caps checks')
NF_R46_HF2
python3 - "$SRC" <<'NF_R46_HF3'
from pathlib import Path
import sys
root=Path(sys.argv[1])
files={}
def change(rel, old, new):
 p=root/rel; s=files.get(p,p.read_text()); n=s.count(old)
 if n!=1: raise SystemExit(f'R46 HF3 unexpected anchor ({n}): {rel}: {old[:100]}')
 files[p]=s.replace(old,new,1)
change('src/trt/trt.h', 'trt_route trt_module_catalog_route(const char* name);', """trt_route trt_module_catalog_route(const char* name);
// An actual registered builtin export table, not a catalog placeholder.
int trt_module_builtin_has_exports(const char* name);""")
change('src/trt/module_table.cpp', 'int trt_module_serviceable(const char* name) {', """int trt_module_builtin_has_exports(const char* name) {
  if (!name) return 0;
  const int mi = find_module(name);
  if (mi < 0 || g_modules[mi].route != TRT_ROUTE_BUILTIN) return 0;
  const builtin_mod& m = g_modules[mi];
  for (int i = 0; i < m.fn_count; ++i)
    if (m.fns[i].name && m.fns[i].fn) return 1;
  return 0;
}

int trt_module_serviceable(const char* name) {""")
change('src/trt/x86_bridge.cpp', """    if (!x86_is_os_or_bridge_module(base_with_ext)) {
        ctx->last_error = 126; // ERROR_MOD_NOT_FOUND""", """    // A built-in implementation is a valid fallback after the disk lookup.
    // Do not admit absent modules, empty catalog entries or stub routes.
    if (!x86_is_os_or_bridge_module(base_with_ext) &&
        !trt_module_builtin_has_exports(base_with_ext)) {
        ctx->last_error = 126; // ERROR_MOD_NOT_FOUND""")
extra="""// HF3: distinguish implemented virtual DLLs from unavailable modules.
static u32 TRT_GUEST_ABI nf_hf3_probe_export() { return 42; }
static void test_r46_hf3_loader_registry() {
  static const trt_named_fn probe[] = {{"Probe", reinterpret_cast<void*>(&nf_hf3_probe_export)}};
  trt_module_register("nf_hf3_real.dll", TRT_ROUTE_BUILTIN, probe, 1);
  trt_module_register("nf_hf3_empty.dll", TRT_ROUTE_BUILTIN, nullptr, 0);
  trt_module_register("nf_hf3_stub.dll", TRT_ROUTE_STUB, probe, 1);
  x86_context ctx{};
  x86_cpu_init(&ctx);
  constexpr u32 stack = 0x11000, text = 0x12000;
  const bool committed = x86_mem_commit(&ctx, 0x10000, 0x10000) == 0;
  check(committed, "HF3 registry guest fixture");
  if (!committed) { x86_cpu_reset(&ctx); return; }
  ctx.regs.esp = stack;
  int nargs = 0, cdecl = 0;
  auto load = [&](const char* dll) {
    strcpy(reinterpret_cast<char*>(ctx.mem.base + text), dll);
    x86_mem_write32(&ctx, stack + 4, text);
    ctx.last_error = 0;
    return x86_dispatch_import(&ctx, -1, "kernel32", "LoadLibraryA", &nargs, &cdecl);
  };
  auto proc = [&](u32 mod, const char* symbol) {
    strcpy(reinterpret_cast<char*>(ctx.mem.base + text), symbol);
    x86_mem_write32(&ctx, stack + 4, mod);
    x86_mem_write32(&ctx, stack + 8, text);
    ctx.last_error = 0;
    return x86_dispatch_import(&ctx, -1, "kernel32", "GetProcAddress", &nargs, &cdecl);
  };
  const u32 implemented = load("NF_HF3_REAL.DLL");
  check(implemented != 0, "HF3 registered non-whitelisted builtin loads");
  check(implemented && trt_pe32_is_trap(proc(implemented, "Probe")), "HF3 registered export resolves to guest trap");
  check(implemented && proc(implemented, "NotAnExport") == 0 && ctx.last_error == 127,
        "HF3 missing symbol keeps ERROR_PROC_NOT_FOUND");
  for (const char* dll : {"nf_hf3_absent.dll", "nf_hf3_empty.dll", "nf_hf3_stub.dll"})
    check(load(dll) == 0 && ctx.last_error == 126, "HF3 absent/empty/stub module keeps ERROR_MOD_NOT_FOUND");
  check(proc(0, "Probe") == 0 && ctx.last_error == 6, "HF3 invalid handle keeps ERROR_INVALID_HANDLE");
  check(load("kernel32.dll") != 0, "HF3 existing OS allowlist preserved");
  x86_cpu_reset(&ctx);
}
"""
change('tests/test_telemetry_fixes.cpp','int main(int argc, char** argv) {',extra+chr(10)+'int main(int argc, char** argv) {')
change('tests/test_telemetry_fixes.cpp','  test_versioned_ci_imports();','  test_versioned_ci_imports();'+chr(10)+'  test_r46_hf3_loader_registry();')
for p,s in files.items(): p.write_text(s)
print('PASS: HF3 PE32 loader accepts registered builtin export tables; missing module and procedure errors retained; registry regression checks added')
NF_R46_HF3
python3 - "$SRC" "$ROOT" <<'NF_R47_SOURCE'
from pathlib import Path
import base64, hashlib, json, lzma, sys, xml.etree.ElementTree as ET
src, root = Path(sys.argv[1]), Path(sys.argv[2])
payload=base64.b64decode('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',validate=True)
assert hashlib.sha256(payload).hexdigest()=='54e689ef302234b18f26707dd3c49fed0446608c7728d42679a56100a1e598a9', 'R47 transfer digest mismatch'
files=json.loads(lzma.decompress(payload))
assert set(files)=={'PATCH/r47.patch','TESTS/test-call-boundary.cpp','TESTS/test-stack-width.cpp','TESTS/test-width.cpp','apply.sh','qualify.sh','SHA256SUMS'}
dest=root/'r47-candidate'
assert not dest.exists()
for name,content in files.items():
 p=dest/name
 p.parent.mkdir(parents=True,exist_ok=True)
 p.write_text(content)
manifest=src/'package/AppxManifest.xml'; s=manifest.read_text()
identity=ET.fromstring(s).find('{*}Identity')
assert identity is not None and identity.attrib=={'Name':'NativeFusion.BlackBoxCollection','Publisher':'CN=NativeFusionDev','Version':'0.1.12.0','ProcessorArchitecture':'x64'}
assert s.count('Version="0.1.12.0"')==1
manifest.write_text(s.replace('Version="0.1.12.0"','Version="0.1.13.0"',1))
checker=root/'check-package.py'; s=checker.read_text()
assert s.count("'Version':'0.1.12.0'")==1
checker.write_text(s.replace("'Version':'0.1.12.0'","'Version':'0.1.13.0'",1))
print('PASS: R47 source transfer and manifest identity 0.1.13.0')
NF_R47_SOURCE
(cd "$ROOT/r47-candidate" && sha256sum -c SHA256SUMS) | tee "$REPORT/r47-source-integrity.log"
bash "$ROOT/r47-candidate/apply.sh" "$SRC" 2>&1 | tee "$REPORT/r47-apply.log"
python3 - "$SRC" "$ROOT" <<'NF_R48_SOURCE'
from pathlib import Path
import base64, hashlib, json, lzma, sys, xml.etree.ElementTree as ET
src, root = Path(sys.argv[1]), Path(sys.argv[2])
payload=base64.b64decode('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',validate=True)
assert hashlib.sha256(payload).hexdigest()=='e42f5931012ddd624c71a09b939ae2e4b09f858c7e0d639897ea09f1f1e57993', 'R48 transfer digest mismatch'
files=json.loads(lzma.decompress(payload))
assert set(files)=={'PATCH/test-width.patch','TESTS/test-movntq.cpp','TESTS/test-test-width.cpp','apply.sh','qualify.sh','SHA256SUMS'}
dest=root/'r48-candidate'
assert not dest.exists()
for name,content in files.items():
 p=dest/name
 p.parent.mkdir(parents=True,exist_ok=True)
 p.write_text(content)
manifest=src/'package/AppxManifest.xml'; s=manifest.read_text()
identity=ET.fromstring(s).find('{*}Identity')
assert identity is not None and identity.attrib=={'Name':'NativeFusion.BlackBoxCollection','Publisher':'CN=NativeFusionDev','Version':'0.1.13.0','ProcessorArchitecture':'x64'}
assert s.count('Version="0.1.13.0"')==1
manifest.write_text(s.replace('Version="0.1.13.0"','Version="0.1.14.0"',1))
checker=root/'check-package.py'; s=checker.read_text()
assert s.count("'Version':'0.1.13.0'")==1
checker.write_text(s.replace("'Version':'0.1.13.0'","'Version':'0.1.14.0'",1))
print('PASS: R48 source transfer and manifest identity 0.1.14.0')
NF_R48_SOURCE
(cd "$ROOT/r48-candidate" && sha256sum -c SHA256SUMS) | tee "$REPORT/r48-source-integrity.log"
bash "$ROOT/r48-candidate/apply.sh" "$SRC" 2>&1 | tee "$REPORT/r48-apply.log"
cp "$ROOT/test_r44_profile_evidence.cpp" "$BIN/test_r44_profile_evidence.cpp"
g++ -std=c++17 -Wall -Wextra -Werror -I "$SRC/src/host" "$BIN/test_r44_profile_evidence.cpp" -o "$BIN/nf-r44-profile"
"$BIN/nf-r44-profile" 2>&1 | tee "$REPORT/r44-profile-evidence.log"
g++ -std=c++17 -Wall -Wextra -Werror -I "$ROOT" "$ROOT/test_budget.cpp" -o "$BIN/nf-r41-budget"
"$BIN/nf-r41-budget" 2>&1 | tee "$REPORT/r41-budget.log"
g++ -std=c++20 -O2 -I "$SRC/src/trt" "$ROOT/test-copy-reversed.cpp" "$SRC/src/trt/x86_jit.cpp" -o "$BIN/nf-r41-copy"
"$BIN/nf-r41-copy" 2>&1 | tee "$REPORT/r41-copy.log"
g++ -std=c++17 -Wall -Wextra -Werror -I "$ROOT" "$ROOT/test_lab_vertices.cpp" -o "$BIN/nf-r40-vertices"
"$BIN/nf-r40-vertices" 2>&1 | tee "$REPORT/r40-vertices.log"
g++ -std=c++17 -Wall -Wextra -Werror "$SRC/tests/test_launch_stage.cpp" "$SRC/src/host/launch_stage.cpp" -o "$BIN/nf-hf-launch-stage"
"$BIN/nf-hf-launch-stage" 2>&1 | tee "$REPORT/r39-hf1-launch-stage.log"
g++ -std=c++20 -Wall -Wextra -Werror -I "$ROOT" "$ROOT/test_fixed.cpp" -o "$BIN/nf-r39-fixed-test"
"$BIN/nf-r39-fixed-test" 2>&1 | tee "$REPORT/r39-fixed-policy.log"
g++ -std=c++20 -Wall -Wextra -Werror -I "$SRC/src/trt" "$ROOT/test-runtime-parity.cpp" -o "$BIN/nf-runtime-parity"
"$BIN/nf-runtime-parity" 2>&1 | tee "$REPORT/runtime-parity.log"
g++ -std=c++20 -Wall -Wextra -Werror -I "$SRC/src/trt" "$ROOT/test-display-modes.cpp" -o "$BIN/nf-display-mode-test"
"$BIN/nf-display-mode-test" 2>&1 | tee "$REPORT/display-mode-policy.log"
g++ -std=c++20 -Wall -Wextra -Werror -I "$SRC/src/host" "$ROOT/test_storage.cpp" -o "$BIN/nf-storage-test"
"$BIN/nf-storage-test" "$WORK/nf-storage-fixture" 2>&1 | tee "$REPORT/storage-policy.log"
python3 "$ROOT/fix-pack-verification.py" "$SRC"
python3 - "$SRC" <<'NF_INVENTORY'
import sys
from pathlib import Path
from toolchain.host_prepare import host_sources
root=Path(sys.argv[1])
sources=host_sources((root/'tools/build-host.sh').read_text())
missing=[x for x in sources if not (root/x).is_file()]
if missing: raise SystemExit('Missing host compile sources: '+str(missing))
Path('Logs/host-sources.txt').write_text('\\n'.join(sources)+'\\n')
print('PASS:',len(sources),'unique host compile sources')
NF_INVENTORY
phase=toolchain
''')
once('source "$KIT/checkout-pinned.sh"\n', '''phase=audio-preflight
(
 cd "$SRC"
 for f in bridge_audio bridge_dsound bridge_openal bridge_winmm bridge_wasapi; do
  clang++ -std=c++20 -O2 -Wall -Wextra -Werror -fno-pie -Ithird_party/mono/usr/include/mono-2.0 -fsyntax-only "src/trt/$f.cpp"
  echo "PASS: $f"
 done
 clang++ -std=c++20 -Wall -Wextra -Werror -fPIC -Isrc/trt -Ithird_party/mono/usr/include/mono-2.0 -fsyntax-only third_party/mono-bridges/mono_dllmap_shim.cpp
 bash third_party/mono-bridges/build-real-bridges.sh
 python3 "$ROOT/test-audio-abi.py" third_party/mono-bridges/out
) 2>&1 | tee "$REPORT/audio-preflight.log"
phase=toolchain
source "$KIT/checkout-pinned.sh"
''')
once('phase=host\ncd "$SRC"\nbash third_party/build-fna-stack.sh', '''phase=fna
cd "$SRC"
bash third_party/build-fna-stack.sh 2>&1 | tee "$REPORT/fna-build.log"''')
once('bash tools/build-host.sh out\nphase=package\nbash tools/pack.sh out --no-spoof', '''phase=offline-gate
bash -x tools/build-test.sh 2>&1 | tee "$REPORT/offline-gate.log"
clang++ -std=c++20 -O2 -Wall -no-pie -I "$SRC/src/trt" "$ROOT/test_word.cpp" "$SRC/tests/out/libtrt.a" -lpthread -o "$BIN/nf-r41-word"
"$BIN/nf-r41-word" 2>&1 | tee "$REPORT/r41-word.log"
clang++ -std=c++20 -O2 -Wall -no-pie -I "$SRC/src/trt" "$ROOT/test_frontend.cpp" "$SRC/tests/out/libtrt.a" -lpthread -o "$BIN/nf-r42-frontend"
timeout 30 "$BIN/nf-r42-frontend" 2>&1 | tee "$REPORT/r42-frontend.log"
clang++ -std=c++20 -O2 -Wall -no-pie -I "$SRC/src/trt" "$ROOT/test_events.cpp" "$SRC/tests/out/libtrt.a" -lpthread -o "$BIN/nf-r43-events"
timeout 30 "$BIN/nf-r43-events" 2>&1 | tee "$REPORT/r43-events.log"
cp "$ROOT/test_r44_qualification.cpp" "$BIN/test_r44_qualification.cpp"
clang++ -std=c++20 -O2 -Wall -no-pie -I "$SRC/src/trt" -I "$SRC/src/host" "$BIN/test_r44_qualification.cpp" "$SRC/tests/out/libtrt.a" -lpthread -o "$BIN/nf-r44-qualification"
timeout 30 "$BIN/nf-r44-qualification" 2>&1 | tee "$REPORT/r44-qualification.log"
clang++ -std=c++20 -O2 -Wall -no-pie -I "$SRC/src/trt" "$ROOT/test_r44_streaming.cpp" "$SRC/tests/out/libtrt.a" -lpthread -o "$BIN/nf-r44-streaming"
timeout 30 "$BIN/nf-r44-streaming" 2>&1 | tee "$REPORT/r44-streaming.log"
clang++ -std=c++20 -O2 -Wall -no-pie -I "$SRC/src/trt" "$ROOT/test_r44_media_io.cpp" "$SRC/tests/out/libtrt.a" -lpthread -o "$BIN/nf-r44-media-io"
timeout 30 "$BIN/nf-r44-media-io" "$(mktemp -d)" 2>&1 | tee "$REPORT/r44-media-io.log"
TRT_IO_MMAP_MIN=0 timeout 30 "$BIN/nf-r44-media-io" "$(mktemp -d)" 2>&1 | tee "$REPORT/r44-media-fallback.log"
TRT_IO_MMAP_MIN=1 timeout 30 "$BIN/nf-r44-media-io" "$(mktemp -d)" 2>&1 | tee "$REPORT/r44-media-mmap.log"
clang++ -std=c++20 -O2 -Wall -no-pie -I "$SRC/src/trt" "$ROOT/test_r44_handle.cpp" "$SRC/tests/out/libtrt.a" -lpthread -o "$BIN/nf-r44-handle"
timeout 30 "$BIN/nf-r44-handle" "$(mktemp -d)" 2>&1 | tee "$REPORT/r44-handle.log"
clang++ -std=c++20 -O2 -Wall -no-pie -I "$SRC/src/trt" "$ROOT/test_r44_cursor.cpp" "$SRC/tests/out/libtrt.a" -lpthread -o "$BIN/nf-r44-cursor"
mkdir -p "$WORK/r44-cursor-fixtures/fallback" "$WORK/r44-cursor-fixtures/mmap"
TRT_IO_MMAP_MIN=0 timeout 30 "$BIN/nf-r44-cursor" "$WORK/r44-cursor-fixtures/fallback" 2>&1 | tee "$REPORT/r44-cursor-fallback.log"
TRT_IO_MMAP_MIN=1 timeout 30 "$BIN/nf-r44-cursor" "$WORK/r44-cursor-fixtures/mmap" 2>&1 | tee "$REPORT/r44-cursor-mmap.log"
clang++ -std=c++20 -O2 -Wall -no-pie -I "$SRC/src/trt" "$ROOT/test_r45.cpp" "$SRC/tests/out/libtrt.a" -lpthread -o "$BIN/nf-r45-abi"
timeout 30 "$BIN/nf-r45-abi" 2>&1 | tee "$REPORT/r45-abi.log"
bash "$ROOT/r46-candidate/qualify.sh" "$SRC" "$SRC/tests/out/libtrt.a" "$WORK/r46-tests" "$REPORT"
bash "$ROOT/r47-candidate/qualify.sh" "$SRC" "$SRC/tests/out/libtrt.a" "$WORK/r47-tests" 2>&1 | tee "$REPORT/r47-gate.log"
bash "$ROOT/r48-candidate/qualify.sh" "$SRC" "$SRC/tests/out/libtrt.a" "$WORK/r48-tests" 2>&1 | tee "$REPORT/r48-gate.log"
echo "PASS: full upstream offline gate" | tee "$REPORT/offline-gate-status.txt"
phase=host
# The complete gate succeeded in this very run; avoid a redundant second execution.
SKIP_GATE=1 bash tools/build-host.sh out 2>&1 | tee "$REPORT/host-build.log"
python3 "$KIT/verify.py" --pe out/layout/tiramisu.exe
phase=package
[[ -z "$(find out/layout -type l -print -quit)" ]] || { echo 'Unexpected symlink in package layout'; exit 6; }
bash tools/pack.sh out --no-spoof 2>&1 | tee "$REPORT/package.log"
python3 "$ROOT/check-package.py" out/NativeFusion-BlackBox-R38.msix out/layout
''')
# Keep the old gate's explicit diagnostics, but never export signing material.
once('phase=verified\n','''phase=verified
echo "PASS: package signed and verified" | tee "$REPORT/package-status.txt"
''')
# Tiramisu 0.2.52 added mandatory native Vulkan shader tests to the Linux gate.
once('libglu1-mesa-dev libx11-dev', 'libglu1-mesa-dev libvulkan-dev mesa-vulkan-drivers glslang-tools libx11-dev')
once('source "$KIT/checkout-pinned.sh"\n', '''phase=graphics-preflight
python3 "$ROOT/test-graphics-deps.py" "$SRC" 2>&1 | tee "$REPORT/graphics-preflight.log"
python3 "$ROOT/verify-shaders.py" "$SRC/src/host/nf_fixed_hlsl.h" 2>&1 | tee "$REPORT/r39-hlsl.log"
phase=toolchain
source "$KIT/checkout-pinned.sh"
''')
p.write_text(s)
