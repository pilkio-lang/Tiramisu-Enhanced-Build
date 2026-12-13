#!/usr/bin/env python3
"""R41 CI-only fix: match the exact UWP environment wrapper after connect_uwp."""
from pathlib import Path
import hashlib,sys
p=Path(sys.argv[1])
raw=p.read_bytes()
assert hashlib.sha256(raw).hexdigest()=="f684f94d0af55f862e37b2f4a4c28b248e9f754ab78784cd14a067a7f9e4797a", "Unexpected R41 integration script"
old=b'getenv("NF_IO_DIAGNOSTIC")'
new=b'nf_host_env("NF_IO_DIAGNOSTIC")'
assert raw.count(old)==2 and raw.count(new)==0, "Unexpected R41 environment anchors"
p.write_bytes(raw.replace(old,new))
print("PASS: R41 UWP diagnostic anchor aligned; no engine algorithm changes")
