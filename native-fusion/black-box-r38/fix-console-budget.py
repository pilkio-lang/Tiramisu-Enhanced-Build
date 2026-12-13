#!/usr/bin/env python3
"""Align the collection's PE32 launch budget with the V14 lab; repair manifest."""
from pathlib import Path
import sys
import xml.etree.ElementTree as ET
root=Path(sys.argv[1])
p=root/'src/host/main.cpp'; m=root/'package/AppxManifest.xml'
s=p.read_text(); xml=m.read_text()
old='    x86_cpu_init(&xctx);\n    xctx.log = &uwp_log;\n'
new='''    x86_cpu_init(&xctx);
    xctx.log = &uwp_log;
    // Match the V14 first-commercial-frame lab, only for collection launches.
    if (name != "selftest") xctx.insn_limit = 250000000ULL;
    snprintf(line, sizeof(line), "NF_R38 PE32_BUDGET=%llu", (unsigned long long)xctx.insn_limit);
    longan::log_line(line);
'''
assert s.count(old)==1, 'Unexpected PE32 launch anchor'
s=s.replace(old,new,1)
for ext in ('.exe','.dll'):
    old_line=f'              <uap:FileType>{ext}</uap:FileType>\n'
    assert xml.count(old_line)==1, 'Unexpected manifest association: '+ext
    xml=xml.replace(old_line,'',1)
old_version='Version="0.1.0.0"'; assert xml.count(old_version)==1
xml=xml.replace(old_version,'Version="0.1.10.0"',1)
r=ET.fromstring(xml); identity=r.find('{*}Identity')
assert identity is not None and identity.attrib=={'Name':'NativeFusion.BlackBoxCollection','Publisher':'CN=NativeFusionDev','Version':'0.1.10.0','ProcessorArchitecture':'x64'}
assert [n.text for n in r.findall('.//{*}FileType')]==['.zip','.iso','.img','.bin','.cue','.bun','.lzc','.ini','.png','.jpg']
p.write_text(s);m.write_text(xml)
print('PASS: host PE32 budget=250000000, manifest associations repaired, package version=0.1.10.0')
