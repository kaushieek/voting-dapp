# 🗳️ AI-Powered Voting dApp

A minimal voting dApp with an AI fraud-detection backend.

## 📁 Project Structure
```
ai-voting-dapp/
├── contracts/
│   └── SimpleVoting.sol
├── scripts/
│   ├── deploy.js
│   └── interact.js
├── test/
│   └── SimpleVoting.test.js
├── frontend/
│   └── index.html
├── ai-backend/
│   ├── app.py
│   ├── test_ai.py
│   └── requirements.txt
├── hardhat.config.js
├── package.json
└── README.md
```

## ✅ Prerequisites
- Node.js 16+ and npm
- Python 3.8+
- MetaMask browser extension

## 🚀 Quick Start (Windows PowerShell)
Open **three** terminals from `C:\Users\<YOU>\ai-voting-dapp`.

### Terminal 1 — Local blockchain
```powershell
npx hardhat compile
npx hardhat node
```
Keep it running.

### Terminal 2 — Deploy contract
```powershell
npx hardhat run scripts/deploy.js --network localhost
```

### Terminal 3 — AI backend
```powershell
cd ai-backend
python -m venv venv
.env\Scripts\activate
pip install -r requirements.txt
python app.py
```

### Frontend (either way)
- Open `frontend/index.html` directly **or**
- Serve it:
```powershell
cd frontend
python -m http.server 8000
```
Then visit http://localhost:8000

### MetaMask
- Add network: RPC `http://127.0.0.1:8545`, Chain ID `31337`
- Import a private key from the Hardhat node output.

## 🧪 Test AI Backend
In a new terminal:
```powershell
cd ai-backend
.env\Scripts\activate
python test_ai.py
```

## 🆘 Troubleshooting
- If `npm install` errors, run `npm init -y` first, then try again.
- If the frontend can’t fetch the AI API, ensure `python app.py` is running on port 5000.
- If MetaMask shows a different network, switch to **Hardhat Local**.
