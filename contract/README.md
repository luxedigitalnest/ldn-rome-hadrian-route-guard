# Hadrian Evidence contract (development stage)

Self-attested, per-reporter hashes of off-chain route observations. An evidence record is not proof of bridge settlement, finality, reserves, or an oracle assertion. The constructor rejects networks other than Hadrian chain 200010. No payable functions, token approvals, or withdrawal paths.

## Reproduce
Obtain Solidity 0.8.30 from the official solc-bin releases, verify its published SHA-256, then run `solc --optimize --evm-version paris --abi --bin -o build HadrianEvidence.sol` from this folder. The 2026-11-30 Windows compiler run succeeded (1218 hex characters of creation bytecode). A read-only Sepolia contract-creation eth_call reverted with WrongChain (chain ID 11155111), as expected. Hadrian creation eth_call was inconclusive. The standalone official Foundry v1.5.1 archive was SHA-256 verified and Anvil chain 200010 ran 9/9 local contract checks (deployment, chain constant, empty state, zero-digest rejection, exact timestamp, event, duplicate rejection, reporter isolation and nonpayable ABI). No public deployment, audit or grant approval is claimed.

## Next
To reproduce local tests, compile the contract as above, start an isolated Anvil on loopback port 18545 with chain ID 200010, and run `python test_contract.py` using Web3.py. Use only disposable local accounts. Public deployment still requires the normal wallet flow, then verify the receipt and link it on Arena. Do not deploy on mainnet. Canonicalize the evidence JSON before hashing; never store personal information in evidence.
