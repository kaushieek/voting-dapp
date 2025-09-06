// Script to interact with the deployed contract for testing
const hre = require("hardhat");

async function main() {
  // Load contract info
  const fs = require('fs');
  const contractInfo = JSON.parse(fs.readFileSync('./contract-info.json', 'utf8'));
  
  // Get contract instance
  const SimpleVoting = await hre.ethers.getContractFactory("SimpleVoting");
  const voting = SimpleVoting.attach(contractInfo.address);
  
  console.log("🗳️  Interacting with SimpleVoting contract at:", contractInfo.address);
  
  // Get signers
  const [owner, voter1, voter2, voter3] = await hre.ethers.getSigners();
  
  console.log("\n📊 Current Results:");
  await displayResults(voting);
  
  console.log("\n🗳️  Casting some test votes...");
  
  try {
    // Cast votes from different accounts
    console.log("Voter 1 voting for Alice...");
    await voting.connect(voter1).vote(0);
    
    console.log("Voter 2 voting for Bob...");
    await voting.connect(voter2).vote(1);
    
    console.log("Voter 3 voting for Alice...");
    await voting.connect(voter3).vote(0);
    
    console.log("Owner voting for Charlie...");
    await voting.connect(owner).vote(2);
    
    console.log("\n✅ Votes cast successfully!");
    
  } catch (error) {
    console.log("❌ Error casting votes:", error.message);
  }
  
  console.log("\n📊 Updated Results:");
  await displayResults(voting);
  
  console.log("\n🔍 Testing double voting prevention...");
  try {
    await voting.connect(voter1).vote(1);
    console.log("❌ This shouldn't happen - double voting was allowed!");
  } catch (error) {
    console.log("✅ Double voting correctly prevented:", error.message);
  }
}

async function displayResults(voting) {
  const [names, votes] = await voting.getResults();
  
  console.log("Candidate Results:");
  for (let i = 0; i < names.length; i++) {
    console.log(`  ${names[i]}: ${votes[i]} votes`);
  }
  
  const totalVotes = votes.reduce((sum, count) => sum + count, 0n);
  console.log(`Total Votes Cast: ${totalVotes}`);
}

main()
  .then(() => process.exit(0))
  .catch((error) => {
    console.error(error);
    process.exit(1);
  });