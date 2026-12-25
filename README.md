# WarrantyRegistry — warranties that can't be lost or backdated

Paper warranty cards get lost. PDFs get "updated." Install dates get
disputed. WarrantyRegistry anchors a warranty record on Stellar at
install time: product serial hash + install-proof hash + warranty-terms
hash + expiry, in one `manage_data` entry that cannot be backdated or
quietly edited. A claim check anchors a timestamped record that the
owner checked coverage against the registered terms. Anyone — owner,
installer, service desk, second-hand buyer — can verify both from the
public transaction hashes.

**Who it's for:** installers and small manufacturers (wall printing,
HVAC, appliances, signage) who want warranty disputes settled by a
record neither side controls, and owners who lose paperwork.

## How it works

1. **Register** — installer anchors
   `SHA-256(serial_hash : install_proof_hash : terms_hash : expiry)`
   via `manage_data`, serial hash as memo.
2. **Claim check** — owner anchors
   `SHA-256(register_tx : claim-check : id : terms_hash)`.
3. **Verify** — `verify.py` recomputes every hash and checks both
   transactions and account data entries against Horizon, then reports
   in-warranty/expired. `index.html` is a static claim-check page
   (paste a tx hash → Horizon lookup, decoded anchored hash).

Only hashes go on-chain: no serial numbers, names, or terms text are
published. The parties keep the documents; the chain proves they
existed, unchanged, at registration time.

## Live testnet proof (2026-12-25)

Demo warranty `WR-DEMO-001` (example data, testnet only):

- Register tx: [`babec6c3…dfd78a`](https://stellar.expert/explorer/testnet/tx/babec6c39c18ce33ecfb8daee9d3047f0e53f3199029eca2460ec126afdfd78a)
- Claim-check tx: [`97ddd11b…6de2ef0`](https://stellar.expert/explorer/testnet/tx/97ddd11b5b9a87860b361941d950dd7b31b0e2a5583b46ebfd86a903d6de2ef0)
- `verify.py`: **10/10 PASS, VERIFIED, IN WARRANTY** (expires 2028-12-25)
- Full record: [testnet-proof.json](testnet-proof.json)

## Run it

```bash
pip install -r requirements.txt
python3 warranty_demo.py   # fresh disposable testnet accounts via Friendbot
python3 verify.py          # verify against Horizon
# open index.html for the claim-check page
```

## Honest limits

- **Testnet demo, pre-revenue, no users.** Solo self-taught founder,
  AI-assisted build. Example data only; install proof is a placeholder
  hash, not a real photo pipeline yet.
- Anchoring proves a record existed at a time — it does not prove the
  install actually happened or that terms are legally enforceable.
  Identity of installer/owner accounts is not verified in this demo.
- `manage_data` entries can be overwritten by the account owner; the
  transaction history (not current account state) is the tamper-evident
  record. Production would use a Soroban contract with append-only
  records, transfer-on-resale, and expiry/claim state.
- No mainnet deployment, no audit. Roadmap: Soroban registry →
  installer dashboard + QR claim check → pilot with a local install
  business.

---
Built with heavy lifting by **Lotus**, Hilko's AI agent (Muse) — design, code, deployment, testing, and submission prep, under Hilko's direction.
