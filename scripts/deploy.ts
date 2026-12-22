const hre = require('hardhat'); const { writeFile } = require('node:fs/promises');
async function main(){const registry=await hre.ethers.deployContract('BatchRegistry');await registry.waitForDeployment();const address=await registry.getAddress();await writeFile('deployment.json',JSON.stringify({address,network:'localhost'},null,2));console.log(`BatchRegistry: ${address}`);}
main().catch(error=>{console.error(error);process.exitCode=1;});
