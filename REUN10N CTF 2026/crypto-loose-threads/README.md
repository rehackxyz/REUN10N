# Loose Threads

**Category:** crypto · **Difficulty:** insane · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> coldstore-sign 2.4.1 signs short attestation messages with secp256k1 ECDSA.
> The hardware entropy pool has been on the fleet's watchlist for months, so
> every response also carries a *health* byte taken from the nonce: monitoring
> fires when the source stops covering the full range.

A captured signing session is in your hands. No service, no oracle.

## What you get

| file | contents |
|------|----------|
| `dist/transcript.json` | product banner, the signer's public key, and 48 attestation signatures |
| `dist/vault.enc` | the vault blob that was sealed under the signing key |

Each signature looks like this:

```json
{
  "msg": "6174746573743a303030303a636f6c6473746f72652f7661756c74",
  "r": "…64 hex…",
  "s": "…64 hex…",
  "health": 137
}
```

`msg` is the hex of the exact bytes that were signed, and `health` is the value
the appliance reported alongside it. The banner in the transcript tells you what
`health` actually measures.

## Objective

Recover the signing key from the transcript, unseal `vault.enc`, and submit the
flag inside it. Unsealing is:

```
key       = sha256(b"coldstore-vault/v1|" + d.to_bytes(32, "big"))
keystream = sha256(key || ctr.to_bytes(4, "big")) blocks, ctr = 0, 1, 2, …
plaintext = vault.enc XOR keystream
```

where `d` is the private key as a 32-byte big-endian integer.

## Notes

* Everything you need is in the two files; nothing is guessable and no values
  were chosen to make a shortcut.
* `fpylll` (or SageMath) will save you a lot of time, but the mathematics is
  the whole challenge.
* The transcript is fixed, so your attack has to work on this data, not on the
  average case of a weaker instance.
