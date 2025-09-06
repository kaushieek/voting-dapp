const { expect } = require("chai");
const { ethers } = require("hardhat");

describe("SimpleVoting", function () {
  let voting;
  let owner;
  let voter1;
  let voter2;
  
  beforeEach(async function () {
    // Get signers
    [owner, voter1, voter2] = await ethers.getSigners();
    
    // Deploy contract
    const SimpleVoting = await ethers.getContractFactory("SimpleVoting");
    voting = await SimpleVoting.deploy(["Alice", "Bob", "Charlie"]);
    await voting.waitForDeployment();
  });
  
  it("Should deploy with correct candidates", async function () {
    const candidateCount = await voting.getCandidateCount();
    expect(candidateCount).to.equal(3);
    
    const candidate0 = await voting.getCandidate(0);
    expect(candidate0.name).to.equal("Alice");
    expect(candidate0.voteCount).to.equal(0);
  });
  
  it("Should allow voting", async function () {
    // Vote for Alice (index 0)
    await voting.connect(voter1).vote(0);
    
    const candidate0 = await voting.getCandidate(0);
    expect(candidate0.voteCount).to.equal(1);
    
    const hasVoted = await voting.checkIfVoted(voter1.address);
    expect(hasVoted).to.be.true;
  });
  
  it("Should prevent double voting", async function () {
    // First vote should work
    await voting.connect(voter1).vote(0);
    
    // Second vote should fail
    await expect(voting.connect(voter1).vote(1))
      .to.be.revertedWith("You have already voted!");
  });
  
  it("Should prevent voting for invalid candidate", async function () {
    await expect(voting.connect(voter1).vote(5))
      .to.be.revertedWith("Invalid candidate index!");
  });
  
  it("Should return correct results", async function () {
    // Cast some votes
    await voting.connect(voter1).vote(0); // Alice
    await voting.connect(voter2).vote(0); // Alice
    await voting.connect(owner).vote(1);   // Bob
    
    const [names, votes] = await voting.getResults();
    expect(names).to.deep.equal(["Alice", "Bob", "Charlie"]);
    expect(votes.map(v => Number(v))).to.deep.equal([2, 1, 0]);
  });
});