#!/usr/bin/env python3
"""WarrantyRegistry — product warranties anchored on Stellar testnet.

Flow:
 1. Installer/manufacturer anchors a warranty record: SHA-256 of
    (serial + install-proof hash + warranty-terms hash + expiry) in a
    manage_data entry, serial hash as transaction memo. The paper
    warranty card can be lost; the anchor cannot be backdated or edited.
 2. Claim check: owner (or service desk) anchors a claim-check hash
    referencing the registration tx — a public, timestamped record
    that a claim was checked against the registered terms.
 3. Anyone verifies registration + claim from public tx hashes
    (verify.py / index.html): serial matches, terms hash matches the
    terms document presented, expiry is in the record.

Disposable Friendbot-funded TESTNET accounts; secrets in memory only,
never written to disk. No mainnet funds, no real customer data.
"""
import hashlib, json, urllib.request
from stellar_sdk import Keypair, Network, Server, TransactionBuilder

server = Server("https://horizon-testnet.stellar.org")

def friendbot(pub):
    import time
    for attempt in range(5):
        try:
            req = urllib.request.Request(f"https://friendbot.stellar.org/?addr={pub}",
                                         headers={"User-Agent": "WarrantyRegistry-demo/0.1"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.status
        except Exception:
            if attempt == 4: raise
            time.sleep(3)

def sha(s): return hashlib.sha256(s.encode()).hexdigest()

warranty = {
    "id": "WR-DEMO-001", "product": "Example UV Wall Printer — mural install",
    "serial": "EX-WP-2026-0042", "installer": "Example Install Co.",
    "owner": "Example Cafe", "installed": "2026-12-25",
    "expires": "2028-12-25", "coverage": "workmanship + print adhesion, 24 months",
}
serial_hash = sha("serial:" + warranty["serial"])
install_proof_hash = sha("install-photo-bytes-placeholder:" + serial_hash)
terms_hash = sha("terms:" + warranty["coverage"] + ":" + warranty["expires"])
record_hash = sha(":".join([serial_hash, install_proof_hash, terms_hash, warranty["expires"]]))

installer, owner = Keypair.random(), Keypair.random()
print("installer", installer.public_key)
print("owner", owner.public_key)
print("friendbot installer", friendbot(installer.public_key))
print("friendbot owner", friendbot(owner.public_key))

# 1) Installer registers the warranty
acct = server.load_account(installer.public_key)
tx = (TransactionBuilder(acct, Network.TESTNET_NETWORK_PASSPHRASE, base_fee=100)
      .append_manage_data_op(f"wr_reg_{warranty['id']}", bytes.fromhex(record_hash))
      .add_hash_memo(bytes.fromhex(serial_hash))
      .set_timeout(60).build())
tx.sign(installer)
register_tx = server.submit_transaction(tx)["hash"]
print("register_tx", register_tx)

# 2) Owner files a claim check against the registered terms
claim_hash = sha(register_tx + ":claim-check:" + warranty["id"] + ":" + terms_hash)
acct = server.load_account(owner.public_key)
tx = (TransactionBuilder(acct, Network.TESTNET_NETWORK_PASSPHRASE, base_fee=100)
      .append_manage_data_op(f"wr_claim_{warranty['id']}", bytes.fromhex(claim_hash))
      .add_hash_memo(bytes.fromhex(record_hash))
      .set_timeout(60).build())
tx.sign(owner)
claim_tx = server.submit_transaction(tx)["hash"]
print("claim_tx", claim_tx)

out = {"network": "stellar-testnet", "warranty": warranty,
       "serial_sha256": serial_hash, "install_proof_sha256": install_proof_hash,
       "terms_sha256": terms_hash, "record_sha256": record_hash,
       "claim_sha256": claim_hash,
       "installer_account": installer.public_key,
       "owner_account": owner.public_key,
       "register_tx": register_tx, "claim_tx": claim_tx,
       "explorer": [f"https://stellar.expert/explorer/testnet/tx/{register_tx}",
                    f"https://stellar.expert/explorer/testnet/tx/{claim_tx}"]}
with open("testnet-proof.json", "w") as f: json.dump(out, f, indent=2)
print(json.dumps(out, indent=2))
