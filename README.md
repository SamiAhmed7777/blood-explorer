# Blood Explorer and Blood Bridge

Proposed companion packages in the same Git repository:
- Blood Explorer: reusable web UI, block / transaction / address views.
- Blood Bridge: small read-only daemon connected to an already authorized local
  node RPC or remote indexed provider.
- Blood Crypto SDK: reusable chain identity, types, codec and adapter interfaces.

No chain download is needed for development. No production service is started.

## Modes and capabilities

| Mode | Storage | Coverage |
| --- | --- | --- |
| RPC passthrough | Bounded cache | Tip, available blocks, transactions when available |
| Indexed remote | Bounded cache | Capabilities explicitly declared and validated by provider |
| Local index (optional) | Grows with history | Historical tx / address lookups if indexed completely |

Never imply complete address history from a pruned node, wallet-only RPC, or an
unindexed endpoint. Address history, UTXO lookup, mempool data, block history,
and per-chain features are independently advertised; unsupported returns 501.
A backend URL is operator config, not a public request parameter.

## Proposed versioned read-only HTTP API

All responses identify configured chain/network, source and consistency anchor
(height/hash). Blockchain identifiers are lowercase validated hexadecimal where
chain rules require it. Atomic amounts are decimal strings. No floating-point
amounts. Paths are normalized and bounded before reaching a backend.

- GET /v1/chains
- GET /v1/{coin}/{network}/status
- GET /v1/{coin}/{network}/block/{height-or-hash}
- GET /v1/{coin}/{network}/tx/{txid}
- GET /v1/{coin}/{network}/address/{address}?cursor=...&limit=...
- GET /v1/{coin}/{network}/mempool (capability-dependent)

Reads at a specific tip must compare chain identity and a fresh anchor before
and after; never return mixed-tip results as current. A changed tip is a
retryable conflict. Historical cache entries must include chain/network and
block hash; invalidate orphaned data after reorg. Do not label an RPC source
a fully verified independent chain. A shared genesis alone may not
distinguish different networks (including TRI).

Use status codes 400 invalid input, 404 confirmed missing, 409 tip conflict,
501 unsupported, 503 unavailable or identity mismatch. Never turn unavailable
or incomplete balances/history into zero or empty lists.

## Security and resource bounds

Only explicit allowlisted read methods; no generic RPC passthrough.
No wallet/key/private-key access, signing, broadcast, or shell commands.
Keep node credentials private; bind bridge to loopback by default, redact
secrets from logs, bound timeouts and concurrent requests, body size, cache
bytes, history page size and RPC batch size. No public exposure by default.
Adapter configuration is an administrator action, never fetched from a URL
provided by a browser. Set disk budget before enabling an optional index.
Use only fictional fixtures or isolated disposable regtest nodes in tests.

## Acceptance

Start with Bitcoin Core and Litecoin Core disposable regtest: no mainnet sync,
generate minimal blocks, test tip, block by height/hash, tx lookup as supported,
missing/unsupported distinction, stale/disagreeing sources and reorgs.
Verify TRI against both existing Classic and TRI7 reference APIs and MAZA
against MazaCore; do not change their consensus or running services. Record
exact node and Blood versions plus logs. Add more coins via documented
adapter capability contract. No paid runners or real funds.

The local reference harness only demonstrates identity validation, strict input
bounds and coherent reads under simulated reorgs; it is not a web server and
does not implement node RPC or address indexing. Run:

    python3 -m unittest discover -s explorer -p 'test_*.py' -v

Native Blood compilation, node tests, public repo and community listing
remain explicit acceptance gates.

## Zero-configuration chain selection (owner requirement)

The normal setup is one locally configured daemon endpoint plus its authorized
RPC authentication, if needed. No manual ticker, chain parameters or explorer
theme selection. The bridge probes read-only protocol methods (e.g. Bitcoin-like
getblockchaininfo/getblockhash(0)/getblockcount/getbestblockhash, then supported
block/transaction methods; legacy dialects can have alternative read calls).
Use only bounded allowlisted probes. Auto-detect capabilities and identity from
the response schema, genesis hash, network discriminator, and independently
pinned historical checkpoints where required. Match a built-in reference
registry to name and label supported chains; network and protocol must match.
A daemon's claimed product name is informational, not proof. Never name a
coin based solely on its port, address prefix, a shared genesis or user-agent.

Unknown compatible daemons get a generic read-only explorer immediately, with
a stable observed fingerprint and an optional clearly marked self-reported
name; unsupported RPC protocols produce a helpful error or require a new
adapter. Ambiguous fingerprints are labeled unknown/ambiguous, not guessed.
Treat a checkpoint unavailable on an unsynced daemon as insufficient evidence.
Bind to one source and re-probe identity on reconnect; clear source-scoped
caches on identity change. No active full-chain download is initiated.
The operator supplies only endpoint/access credentials, not coin selection.

The offline reference includes automatic discovery with synthetic registry
entries (not production chain fingerprints). Real pinned registry entries
and compatibility probes remain to be implemented and verified in Blood.

## Standalone repository
This is a separate Git repository. Its Python reference depends on the sibling blood-crypto-sdk checkout. From this repo root, run `PYTHONPATH=../blood-crypto-sdk:. python3 -m unittest discover -s tests -v`. Native Blood dependency and compilation remain pending.

## Related projects
- [blood-crypto-sdk](https://github.com/SamiAhmed7777/blood-crypto-sdk)
- [blood-wallet](https://github.com/SamiAhmed7777/blood-wallet)
- [blood-evm](https://github.com/SamiAhmed7777/blood-evm)

## Multi-protocol discovery
The SDK now includes bounded loopback-only automatic RPC probes covering UTXO,
EVM and Solana. Candidate metadata for BTC, LTC, DOGE, ETH, SOL and MAZA
does not imply a complete block or transaction browser. This explorer's existing
UTXO block query is not applicable to Solana slots or EVM transaction objects:
protocol-specific views are required. MAZA precedes TRI.
