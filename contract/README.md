# Hadrian Evidence contract (development stage)

Self-attested, per-reporter hashes of off-chain route observations. An evidence record is not proof of bridge settlement, finality, reserves, or an oracle assertion. The constructor rejects networks other than Hadrian chain 200010. No payable functions, token approvals, or withdrawal paths.

## Reproduce
Obtain Solidity 0.8.30 from the official solc-bin releases, verify its published SHA-256, then run `solc --optimize --evm-version paris --abi --bin -o build HadrianEvidence.sol` from this folder. The 2026-11-30 Windows compiler run succeeded (1218 hex characters of creation bytecode). A read-only Sepolia contract-creation eth_call reverted with WrongChain (chain ID 11155111), as expected. Hadrian creation eth_call returned no runtime bytecode, so it was inconclusive; local runtime test dependency downloads timed out. No deployment, runtime success, audit, or grant approval is claimed.

## Next
Run deployment and state-transition tests in an isolated EVM configured with chain ID 200010, then obtain testnet gas and use the normal wallet flow. Deploy, verify contract receipt and link it on Arena. Verify zero-digest and duplicate rejection, reporter isolation and emitted events. Do not deploy on mainnet. Canonicalize the evidence JSON before hashing; never store personal information in evidence.
