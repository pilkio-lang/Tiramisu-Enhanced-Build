#!/usr/bin/env python3
"""Use Enhanced's complete signature verification before matching output."""
import sys
from pathlib import Path
p=Path(sys.argv[1])/'tools/pack.sh';s=p.read_text()
old='''osslsigncode verify -in "$out/$pkg_name.msix" -CAfile "$cert_prefix-ca.pem" \\
  | grep -q 'Signature verification: ok' \\
  || { echo "FATAL: signature verification FAILED" >&2; exit 4; }'''
new='''osslsigncode verify -in "$out/$pkg_name.msix" -CAfile "$cert_prefix-ca.pem" > "$out/signature-verify.log" 2>&1 \\
  || { cat "$out/signature-verify.log"; echo "FATAL: signature verification FAILED" >&2; exit 4; }
cat "$out/signature-verify.log"
grep -Fq 'Signature verification: ok' "$out/signature-verify.log" \\
  || { echo "FATAL: signature verification FAILED" >&2; exit 4; }'''
if s.count(old)!=1: raise SystemExit('Unexpected signature check anchor')
p.write_text(s.replace(old,new,1))
print('PASS: full verifier exit status and output checked, no grep pipe')
