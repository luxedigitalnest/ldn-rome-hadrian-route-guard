# LDN Hadrian Route Guard

Read-only preflight for developers funding Rome Hadrian testnet. The current public bridge endpoint can return both legacy and current Rome routes. The tool checks the live RPC chain ID and only allows active inbound USDC routes for documented test networks, exact six-decimal amounts and advertised limits. It never signs, sends, approves or requests a wallet secret. A successful preflight is not a transaction, a bridge guarantee or an audit of bridge contracts.

## Run
Python 3, standard library only. `python -m unittest -v` then `python route_guard.py --source eip155:11155111 --amount 1`.

Official sources: https://docs.rome.builders/networks/hadrian ; https://docs.rome.builders/apps-on-rome/bridge-api ; https://bridge-api.devnet.romeprotocol.xyz/v1/routes . Hadrian chain ID 200010; legacy 121214 excluded. The app is a testnet-facing developer utility, not a deployed contract. Next milestone: separately authorized wallet connection, real testnet bridge receipt and an on-chain evidence registry. No grant awarded or requested yet.
