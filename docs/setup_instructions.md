# Environment Setup Checklist

## Python
1. Create virtual environment
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```
2. Install dependencies
   ```bash
   pip install -r requirements.txt
   ```

## Node / Hardhat
1. Install Node.js 18 LTS or newer.
2. Install dependencies in the contracts workspace
   ```bash
   cd contracts
   npm install
   cd ..
   ```

## IPFS & Blockchain Sandbox
- Install IPFS CLI from <https://docs.ipfs.tech/install/> and run `ipfs init`.
- Install Ganache GUI or CLI (<https://trufflesuite.com/ganache/>).
- (Optional) Set up Hyperledger Besu or GoQuorum for advanced PoV scenarios.

## Dataset
Follow `docs/dataset_instructions.md` to place CICDDoS2019 CSVs into `data/raw/`.

## Quick Smoke Tests
1. Preprocessing pipeline
   ```bash
   npm run preprocess
   ```
2. IDS training (may take significant time/GPU)
   ```bash
   npm run train
   ```
3. IDS inference API
   ```bash
   npm run serve:ids
   # Visit http://127.0.0.1:8000/docs to inspect the FastAPI docs
   ```
4. Smart contract tests
   ```bash
   cd contracts
   npx hardhat test
   cd ..
   ```

Record results and screenshots in `docs/` for presentation.
