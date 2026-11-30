// SPDX-License-Identifier: MIT
pragma solidity 0.8.30;

/// @notice Self-attested hashes of off-chain Hadrian route observations.
/// @dev Does not attest bridge execution, finality, reserves, or token transfers.
contract HadrianEvidence {
    uint256 public constant HADRIAN_CHAIN = 200010;
    mapping(address => mapping(bytes32 => uint64)) public recordedAt;
    error WrongChain(uint256 actual);
    error InvalidDigest();
    error AlreadyRecorded();
    event EvidenceRecorded(address indexed reporter, bytes32 indexed digest, uint64 recordedAt);

    constructor() {
        if (block.chainid != HADRIAN_CHAIN) revert WrongChain(block.chainid);
    }

    function record(bytes32 digest) external {
        if (digest == bytes32(0)) revert InvalidDigest();
        if (recordedAt[msg.sender][digest] != 0) revert AlreadyRecorded();
        uint64 timestamp = uint64(block.timestamp);
        recordedAt[msg.sender][digest] = timestamp;
        emit EvidenceRecorded(msg.sender, digest, timestamp);
    }
}
