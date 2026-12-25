#!/usr/bin/env python3
"""Verify a WarrantyRegistry record from public Stellar testnet data.

Usage: python3 verify.py [testnet-proof.json]
Recomputes serial/install/terms/record hashes, fetches both
transactions + account data entries from Horizon, checks they match,
and reports whether the warranty is still within its expiry date.
Exit 0 = verified.
"""
import base64, datetime, hashlib, json, sys, urllib.request

HORIZON = "https://horizon-testnet.stellar.org"
def get(path):
    req = urllib.request.Request(HORIZON + path, headers={"User-Agent": "WarrantyRegistry-verify/0.1"})
    with urllib.request.urlopen(req, timeout=30) as r: return json.load(r)
def sha(s): return hashlib.sha256(s.encode()).hexdigest()

p = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "testnet-proof.json"))
w = p["warranty"]; checks = []
def check(name, ok): checks.append(ok); print(("PASS" if ok else "FAIL"), name)

serial_hash = sha("serial:" + w["serial"])
check("serial hash recomputes", serial_hash == p["serial_sha256"])
terms_hash = sha("terms:" + w["coverage"] + ":" + w["expires"])
check("terms hash recomputes", terms_hash == p["terms_sha256"])
record_hash = sha(":".join([serial_hash, p["install_proof_sha256"], terms_hash, w["expires"]]))
check("record hash recomputes", record_hash == p["record_sha256"])
check("claim hash recomputes",
      sha(p["register_tx"] + ":claim-check:" + w["id"] + ":" + terms_hash) == p["claim_sha256"])

for label, tx_hash, acct, key, expect in [
    ("register", p["register_tx"], p["installer_account"], f"wr_reg_{w['id']}", p["record_sha256"]),
    ("claim", p["claim_tx"], p["owner_account"], f"wr_claim_{w['id']}", p["claim_sha256"])]:
    tx = get(f"/transactions/{tx_hash}")
    check(f"{label} tx successful on testnet", tx.get("successful") is True)
    check(f"{label} tx source is expected account", tx.get("source_account") == acct)
    data = get(f"/accounts/{acct}")["data"]
    stored = base64.b64decode(data[key]).hex() if key in data else None
    check(f"{label} manage_data value matches hash", stored == expect)

in_warranty = datetime.date.today().isoformat() <= w["expires"]
print(f"Warranty expires {w['expires']} — {'IN WARRANTY' if in_warranty else 'EXPIRED'}")
print("VERIFIED" if all(checks) else "NOT VERIFIED")
sys.exit(0 if all(checks) else 1)
