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
python3 - "$SRC" "$ROOT" <<'NF_R49_SOURCE'
from pathlib import Path, PurePosixPath
import base64, hashlib, json, lzma, sys, xml.etree.ElementTree as ET
src, root = map(Path, sys.argv[1:])
payload=base64.b64decode(
    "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", validate=True)
assert hashlib.sha256(payload).hexdigest() == "e4ebd6f4b8fd531bb8ccb8cc59fc733352f2398769ac1689e651548f7568cc92", "R49 transfer digest mismatch"
files=json.loads(lzma.decompress(payload))
assert len(files)==58, "unexpected R49 file inventory"
dest=root/"r49-candidate"
assert not dest.exists(), "R49 staging directory already exists"
for name, content in files.items():
 p=PurePosixPath(name)
 assert not p.is_absolute() and ".." not in p.parts
 assert name in ("apply-unified.sh", "qualify-unified.sh") or name.startswith("STAGES/")
 target=dest/name
 target.parent.mkdir(parents=True,exist_ok=True)
 target.write_text(content)
manifest=src/"package/AppxManifest.xml"; s=manifest.read_text()
identity=ET.fromstring(s).find("{*}Identity")
assert identity is not None and identity.attrib=={"Name":"NativeFusion.BlackBoxCollection","Publisher":"CN=NativeFusionDev","Version":"0.1.14.0","ProcessorArchitecture":"x64"}
assert s.count('Version="0.1.14.0"')==1
checker=root/"check-package.py"; c=checker.read_text()
assert c.count("'Version':'0.1.14.0'")==1
manifest.write_text(s.replace('Version="0.1.14.0"','Version="0.1.15.0"',1))
checker.write_text(c.replace("'Version':'0.1.14.0'","'Version':'0.1.15.0'",1))
# R49 HF1: retain the two comments added by the pinned runtime-parity stage.
stage=dest/"STAGES/01-core"
patch=stage/"PATCH/r49-core.patch"
s=patch.read_text()
oldhash="cd14b97e14a56b09f04d7bca084026961d9f7e434292165f4190396ce6dc8ce3"
newhash="14732b7bfe97e559c8e9238a6b8a1ba9529a92fdef257b1fe850fc21eca0cc3e"
assert hashlib.sha256(patch.read_bytes()).hexdigest()==oldhash
nl=chr(10)
comments=["// Do not change any timer scheduling, callback, or synchronization semantics.","// UWP log_line flushes every line under a shared lock; sample successes only."]
before=nl.join(["static uint32_t nf_timer32_next=1;"]+comments+["static void nf_timer32_report("])
assert (src/"src/trt/x86_bridge.cpp").read_text().count(before)==1, "R49 HF1: unexpected timer source context"
a="@@ -3625,10 +3627,12 @@"
b=nl.join(["+static nf_timer_pool::Pool nf_timer32_pool;"," static void nf_timer32_report("])
replacement=nl.join(["+static nf_timer_pool::Pool nf_timer32_pool;"]+[" "+line for line in comments]+[" static void nf_timer32_report("])
assert s.count(a)==s.count(b)==1
s=s.replace(a,"@@ -3625,12 +3627,14 @@",1).replace(b,replacement,1)
assert hashlib.sha256(s.encode("utf-8")).hexdigest()==newhash
patch.write_text(s)
checks=stage/"SHA256SUMS"
manifest_text=checks.read_text()
entry=oldhash+"  PATCH/r49-core.patch"
assert manifest_text.count(entry)==1
checks.write_text(manifest_text.replace(entry,newhash+"  PATCH/r49-core.patch",1))
print("PASS: R49 HF1 exact timer context reconciliation; production changes and strict patch gate preserved")
print("PASS: R49 source transfer and manifest identity 0.1.15.0")
NF_R49_SOURCE
NF_R49_EXPERIMENTAL_AUDIO=1 bash "$ROOT/r49-candidate/apply-unified.sh" "$SRC" 2>&1 | tee "$REPORT/r49-apply.log"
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
# R46 through R48 were qualified immediately above; add the complete R49 stage gate.
for stage in 01-core 02-compact 03-fallback 04-bulk; do
  bash "$ROOT/r49-candidate/STAGES/$stage/qualify.sh" "$SRC" "$SRC/tests/out/libtrt.a" "$REPORT/r49-gate/$stage" 2>&1 | tee "$REPORT/r49-$stage.log"
done
for stage in 05-console 06-indexed 07-index-ring; do
  bash "$ROOT/r49-candidate/STAGES/$stage/qualify.sh" "$SRC" "$REPORT/r49-gate/$stage" 2>&1 | tee "$REPORT/r49-$stage.log"
done
bash "$ROOT/r49-candidate/STAGES/01-core/qualify-host-audio-mock.sh" "$SRC" "$REPORT/r49-gate/audio" 2>&1 | tee "$REPORT/r49-audio.log"
echo "PASS: R49 seven-stage qualification and experimental audio mock" | tee "$REPORT/r49-gate-status.txt"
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
