const { expect } = require('chai');
const { ethers } = require('hardhat');
describe('BatchRegistry', function () {
  it('registers batches, emits metadata, and returns stored values', async function () {
    const [creator] = await ethers.getSigners();
    const registry = await ethers.deployContract('BatchRegistry');
    const root = ethers.keccak256(ethers.toUtf8Bytes('root'));
    const manifest = ethers.keccak256(ethers.toUtf8Bytes('manifest'));
    const tx = await registry.registerBatch(root, 3, manifest);
    const receipt = await tx.wait();
    const event = receipt.logs.map((log) => { try { return registry.interface.parseLog(log); } catch { return null; } }).find((item) => item?.name === 'BatchRegistered');
    expect(event.args.batchId).to.equal(1n);
    expect(event.args.merkleRoot).to.equal(root);
    expect(event.args.fileCount).to.equal(3n);
    expect(event.args.manifestHash).to.equal(manifest);
    expect(event.args.creator).to.equal(creator.address);
    const batch = await registry.getBatch(1);
    expect(batch.merkleRoot).to.equal(root);
    expect(batch.fileCount).to.equal(3n);
    expect(batch.manifestHash).to.equal(manifest);
    expect(batch.creator).to.equal(creator.address);
    expect(batch.createdAt).to.be.greaterThan(0n);
    expect(await registry.batchExists(1)).to.equal(true);
    expect(await registry.getBatchCount()).to.equal(1n);
    await registry.registerBatch(root, 1, manifest);
    expect(await registry.getBatchCount()).to.equal(2n);
  });
  it('rejects empty root and zero files', async function () {
    const registry = await ethers.deployContract('BatchRegistry');
    const manifest = ethers.ZeroHash;
    let emptyRootFailed = false;
    try { await registry.registerBatch(ethers.ZeroHash, 1, manifest); } catch { emptyRootFailed = true; }
    expect(emptyRootFailed).to.equal(true);
    let emptyBatchFailed = false;
    try { await registry.registerBatch(ethers.keccak256(ethers.toUtf8Bytes('r')), 0, manifest); } catch { emptyBatchFailed = true; }
    expect(emptyBatchFailed).to.equal(true);
  });
});
