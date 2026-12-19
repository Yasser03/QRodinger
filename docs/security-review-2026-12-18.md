# QRodinger Vault — Security Review (Phase 4) 🔐

> 📌 **Snapshot of 18 December 2026.** Paths, prices and decisions are as of that date; the [README](../README.md) and the [commercial plan](commercial-plan.md) describe the current state.

Date: 18 December 2026
Scope: `vault/vault.py` (the QRV1 reference implementation) and the
format as documented in `vault/README.md`. The in-browser App's
JavaScript implementation was **not** re-audited line-by-line here;
see condition 3 below.

---

## 📌 Verdict

**PASS, with conditions.** The construction is sound and standard:
AES-256-GCM from the `cryptography` library, a fresh random 16-byte
salt and 12-byte IV per container, the photo's fingerprint bound as
GCM additional authenticated data, and honest product documentation.
Nothing exotic needed fixing. The conditions below are about claims
and passphrase guidance, not about the cipher.

---

## 🔬 What was verified

| Property | Result |
|---|---|
| Round-trip | Byte-identical restore (SHA-256 match) |
| Legacy containers (310k iterations) | Still open byte-identically after the upgrade |
| Wrong passphrase | Rejected (GCM tag) — now a clean one-line error, exit 1 (was a raw `InvalidTag` traceback) |
| Flipped ciphertext byte | Rejected |
| Tampered fingerprint header | Rejected — the fingerprint is the GCM AAD |
| Tampered salt / IV | Rejected (tag failure) |
| Crafted iteration count (2 × 10⁹) | **Was:** the opener would burn CPU for hours. **Now:** refused instantly outside 100k–5M bounds |
| Malformed / non-container file | Clean error, no traceback |

All of the above are pinned as regression tests in
`tests/test_vault_security.py` (suite total: 31 passed).

---

## 🧠 Design notes (why the construction is sound)

- **Key uniqueness:** the random per-container salt makes every key
  unique, so the random 96-bit IV cannot repeat under the same key
  in practice — the standard GCM failure mode does not apply.
- **The fingerprint is a salt, not a secret** — and the product
  already says so. It is printed on the Heirloom certificate; it
  contributes domain separation (a container is bound to its photo),
  and *zero* secrecy. All secrecy comes from the passphrase. Opening
  a container uses the fingerprint stored in its header, so opening
  never depends on recomputing the scattering across platforms.
- **Unauthenticated header fields** (`iterations`, `salt`, `iv`,
  `mime`, `name`) sit outside the GCM AAD. Flipping any of them can
  only make opening fail (denial), never silently succeed — except
  `iterations`, which was an opener-side hang risk and is now
  bounds-checked. `mime`/`name` are cosmetic; no code path may ever
  execute or auto-open a restored file based on them.

---

## 🛠️ Changes made in this phase

1. New containers now use **600,000** PBKDF2-HMAC-SHA256 iterations
   (the current OWASP recommendation; 310,000 was the 2023 figure).
   The count is stored per container, so nothing already sealed is
   stranded — verified above.
2. All failure modes raise a clean `VaultError`; the CLI prints one
   line and exits 1.
3. KDF iteration bounds (100k–5M) refuse crafted containers.
4. The CLI accepts `-` as the passphrase argument and prompts with
   `getpass`, keeping the passphrase out of shell history and the
   process list.
5. `vault/README.md` now states the passphrase guidance explicitly.

---

## ⚖️ Conditions (binding before Vault is marketed as storage)

1. **Passphrase guidance ships with the product.** The security of a
   vault *is* the entropy of its passphrase: anyone holding the
   `.qrvault` file can guess offline at GPU speed. Four random words
   or 12+ characters is the floor we tell customers. A short or
   obvious passphrase can be brute-forced — marketing must never
   imply the cipher rescues a weak passphrase.
2. **Positioning stays as written:** a keepsake vault on a standard
   cipher, *not* a substitute for dedicated security tooling for
   high-risk secrets. No "unbreakable", "military-grade" or
   "quantum-proof" language — the quantum part is the key's
   photo-bound salt, not quantum cryptography.
3. **App parity must be re-verified before launch.** The App seals
   at 310,000 iterations in JavaScript; Python opens those fine
   (count is read from the container). Before relying on the reverse
   direction — App opening *new* Python-sealed 600,000-iteration
   containers — confirm the App reads the iteration count from the
   container rather than assuming 310,000, and re-run the
   cross-implementation open test in both directions.

---

## ⏳ Considered and deferred

- **Argon2id** would resist GPU guessing far better than PBKDF2.
  Switching the KDF changes the format and breaks App parity, so it
  belongs in a deliberate **QRV2** (which should also bind the whole
  header as AAD). Recommendation: adopt QRV2 before any push to sell
  Vault as a headline feature; QRV1 remains acceptable for the
  keepsake positioning above.
- Key zeroisation is not achievable meaningfully in Python and is
  out of scope for this threat model.

---

*Part of the [QRödinger documentation](README.md) ⚛️ · All rights reserved*
