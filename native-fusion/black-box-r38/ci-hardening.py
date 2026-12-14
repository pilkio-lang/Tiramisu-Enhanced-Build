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
