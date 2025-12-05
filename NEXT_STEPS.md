# Immediate Implementation Tasks

1. **Environment Setup**
   - Create Python virtual environment and install requirements (TensorFlow/PyTorch, pandas, scikit-learn, imbalanced-learn, FastAPI, uvicorn).
   - Install Node.js dependencies (Truffle/Hardhat, web3.js, chai, mocha).
   - Install and configure IPFS CLI + Ganache (or alternative PoV-ready Ethereum client).

2. **Dataset Pipeline**
   - Download CICDDoS2019 03-11 subset into `data/raw/`.
   - Implement the placeholder logic inside `scripts/preprocess_dataset.py` and generate processed splits in `data/processed/`.
   - Document feature selection (24 features) in `docs/notes.md`.

3. **IDS Model Development**
   - Start `ids/notebooks/ids_training.ipynb` for exploratory analysis.
   - Train GRU and LSTM baselines first; export weights to `ids/models/`.
   - Record metrics (accuracy, precision, recall, FAR, MCC) per validator architecture.

4. **Smart Contract Layer**
   - Initialize Truffle/Hardhat project inside `contracts/`.
   - Add access-control modifiers (only validators) in the Solidity placeholders.
   - Write real unit tests in `contracts/test/*.test.js` and run against Ganache.

5. **Integration + Automation**
   - Connect `ids/inference_service.py` to blockchain via web3 client to trigger alerts.
   - Build event listener script in `scripts/` to listen for `AlertRaised` events and call `blacklistIP`.
   - Design Docker Compose file to orchestrate IDS service, Ganache, IPFS, and listeners.

6. **Documentation & Presentation**
   - Update `OTIIoT_project_plan.md` with progress snapshots.
   - Capture screenshots/metrics for `docs/`.
   - Prepare presentation slides guided by the professor-friendly checklist.
