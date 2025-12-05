# OTI-IoT Implementation Workspace

This repository re-creates the "OTI-IoT: A Blockchain-based Operational Threat Intelligence Framework for Multi-vector DDoS Attacks" project. It follows the professor-friendly guide in `OTIIoT_project_plan.md`.

## Structure
- `configs/` – feature lists and configuration files.
- `data/` – datasets, preprocessing outputs, and IPFS helpers.
  - `raw/` – place the CICDDoS2019 CSVs here (see `docs/dataset_instructions.md`).
  - `processed/` – generated train/val/test splits + metadata.
- `ids/` – notebooks, training scripts, inference API, and exported IDS models.
- `contracts/` – Solidity smart contracts, Hardhat config, and tests.
- `scripts/` – automation (dataset preprocessing, future event listeners).
- `docs/` – setup guides, diagrams, professor notes.

## Quick Start
1. Read `docs/setup_instructions.md` for environment prep.
2. Obtain dataset using `docs/dataset_instructions.md` (manual download required).
3. Run preprocessing:
   ```bash
   npm run preprocess
   ```
4. Train IDS models (long-running):
   ```bash
   npm run train
   ```
5. Launch inference API to feed alerts into blockchain workflows:
   ```bash
   npm run serve:ids
   ```

## Smart Contracts
- Attack prevention logic: `contracts/AttackPreventionAccessControl.sol`
- Alert propagation logic: `contracts/AlertMessagePropagation.sol`
- Tests: `contracts/test/*.test.js`
- Hardhat config: `contracts/hardhat.config.js`

## Machine Learning
- Preprocessing pipeline: `scripts/preprocess_dataset.py`
- Model training: `ids/train_models.py`
- Inference API (FastAPI): `ids/inference_service.py`

## Task Tracker
Immediate tasks live in `NEXT_STEPS.md`. Keep it updated as you complete phases.
