const hre = require("hardhat");

async function main() {
  console.log("Starting deployment...");

  // Get the contract factory
  const SimpleVoting = await hre.ethers.getContractFactory("SimpleVoting");
  
  // Define the candidates
  const candidates = ["Alice", "Bob", "Charlie"];
  
  console.log("Deploying SimpleVoting contract with candidates:", candidates);
  
  // Deploy the contract
  const voting = await SimpleVoting.deploy(candidates);
  
  // Wait for deployment to finish
  await voting.waitForDeployment();
  
  const contractAddress = await voting.getAddress();
  console.log("SimpleVoting contract deployed to:", contractAddress);
  
  // Verify the deployment by getting candidates
  console.log("\nVerifying deployment...");
  const candidateCount = await voting.getCandidateCount();
  console.log("Number of candidates:", candidateCount.toString());
  
  for (let i = 0; i < candidateCount; i++) {
    const candidate = await voting.getCandidate(i);
    console.log(`Candidate ${i}: ${candidate.name} - ${candidate.voteCount} votes`);
  }
  
  // Save contract address and ABI for frontend
  const fs = require('fs');
  const contractInfo = {
    address: contractAddress,
    abi: voting.interface.format('json')
  };
  
  fs.writeFileSync('./contract-info.json', JSON.stringify(contractInfo, null, 2));
  console.log("\nContract info saved to contract-info.json");
}

main()
  .then(() => process.exit(0))
  .catch((error) => {
    console.error(error);
    process.exit(1);
  });