// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;
contract BatchRegistry {
    struct Batch { uint256 id; bytes32 merkleRoot; uint256 fileCount; bytes32 manifestHash; address creator; uint256 createdAt; bool exists; }
    uint256 private batchCount;
    mapping(uint256 => Batch) private batches;
    event BatchRegistered(uint256 indexed batchId, bytes32 indexed merkleRoot, uint256 fileCount, bytes32 manifestHash, address indexed creator, uint256 createdAt);
    function registerBatch(bytes32 merkleRoot, uint256 fileCount, bytes32 manifestHash) external returns (uint256 batchId) {
        require(merkleRoot != bytes32(0), "Empty root"); require(fileCount > 0, "Empty batch");
        batchId = ++batchCount; uint256 createdAt = block.timestamp;
        batches[batchId] = Batch(batchId, merkleRoot, fileCount, manifestHash, msg.sender, createdAt, true);
        emit BatchRegistered(batchId, merkleRoot, fileCount, manifestHash, msg.sender, createdAt);
    }
    function getBatch(uint256 batchId) external view returns (Batch memory) { require(batches[batchId].exists, "Unknown batch"); return batches[batchId]; }
    function getBatchCount() external view returns (uint256) { return batchCount; }
    function batchExists(uint256 batchId) external view returns (bool) { return batches[batchId].exists; }
}
