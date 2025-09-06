// SPDX-License-Identifier: MIT
pragma solidity ^0.8.19;

contract SimpleVoting {
    // Structure to store candidate information
    struct Candidate {
        string name;
        uint256 voteCount;
    }
    
    // Array to store all candidates
    Candidate[] public candidates;
    
    // Mapping to track if an address has already voted
    mapping(address => bool) public hasVoted;
    
    // Mapping to track which candidate each address voted for (for audit purposes)
    mapping(address => uint256) public voterChoice;
    
    // Events to emit when actions happen
    event VoteCast(address indexed voter, uint256 indexed candidateIndex, string candidateName);
    event CandidateAdded(string candidateName, uint256 candidateIndex);
    
    // Contract owner
    address public owner;
    
    // Constructor to initialize the contract
    constructor(string[] memory _candidateNames) {
        owner = msg.sender;
        
        // Add all candidates to the candidates array
        for (uint256 i = 0; i < _candidateNames.length; i++) {
            candidates.push(Candidate({
                name: _candidateNames[i],
                voteCount: 0
            }));
            emit CandidateAdded(_candidateNames[i], i);
        }
    }
    
    // Function to vote for a candidate
    function vote(uint256 _candidateIndex) public {
        // Check if the voter has already voted
        require(!hasVoted[msg.sender], "You have already voted!");
        
        // Check if the candidate index is valid
        require(_candidateIndex < candidates.length, "Invalid candidate index!");
        
        // Mark the voter as having voted
        hasVoted[msg.sender] = true;
        
        // Record which candidate they voted for
        voterChoice[msg.sender] = _candidateIndex;
        
        // Increment the candidate's vote count
        candidates[_candidateIndex].voteCount++;
        
        // Emit the vote event
        emit VoteCast(msg.sender, _candidateIndex, candidates[_candidateIndex].name);
    }
    
    // Function to get the total number of candidates
    function getCandidateCount() public view returns (uint256) {
        return candidates.length;
    }
    
    // Function to get candidate information by index
    function getCandidate(uint256 _index) public view returns (string memory name, uint256 voteCount) {
        require(_index < candidates.length, "Invalid candidate index!");
        Candidate memory candidate = candidates[_index];
        return (candidate.name, candidate.voteCount);
    }
    
    // Function to get all candidates at once
    function getAllCandidates() public view returns (Candidate[] memory) {
        return candidates;
    }
    
    // Function to check if an address has voted
    function checkIfVoted(address _voter) public view returns (bool) {
        return hasVoted[_voter];
    }
    
    // Function to get voting results summary
    function getResults() public view returns (string[] memory names, uint256[] memory votes) {
        names = new string[](candidates.length);
        votes = new uint256[](candidates.length);
        
        for (uint256 i = 0; i < candidates.length; i++) {
            names[i] = candidates[i].name;
            votes[i] = candidates[i].voteCount;
        }
        
        return (names, votes);
    }
}