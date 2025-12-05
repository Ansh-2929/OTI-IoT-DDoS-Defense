# OTI-IoT Project Status Report

## Snapshot - 2025-10-03
- Repository scaffolded with data pipeline, IDS training, and smart contract workspaces.
- CICDDoS2019 (03-11) raw CSVs staged in `data/raw/`; processed outputs not yet generated.
- Core preprocessing and training scripts implemented end-to-end but unvalidated on real runs.

## Completed / In-Place
- **Data Pipeline**: `scripts/preprocess_dataset.py` now includes full ingest -> clean -> SMOTE -> split workflow with CLI flags.
- **Configuration**: Feature list placeholder stored in `configs/features_03_11.json`; dataset/download guides written under `docs/`.
- **ML Training Harness**: `ids/train_models.py` orchestrates GRU/LSTM family training, metrics export, and model serialization.
- **Inference API Skeleton**: FastAPI service (`ids/inference_service.py`) scaffolded with request/response models for blockchain integration.
- **Smart Contract Workspace**: Hardhat project bootstrapped; Solidity skeletons for prevention (`AttackPreventionAccessControl.sol`) and alert propagation (`AlertMessagePropagation.sol`) defined with emitted events.
- **Project Tooling**: Root `package.json` wires npm scripts (`preprocess`, `train`, `serve:ids`); requirements lists Python deps.

## Outstanding Work
### Data & Features
- Run preprocessing on the staged CSVs; confirm feature name alignment between the script defaults and the JSON list (current mismatch will raise `KeyError`).
- Document the finalized 24-feature selection and preprocessing metrics in `docs/notes.md` once validated.
- Populate `data/processed/` with train/val/test splits and metadata; push large files to remote storage if needed.

### IDS Models
- Execute `ids/train_models.py` per architecture; capture metrics, confusion matrices, and export weights into `ids/models/`.
- Log experiment settings/results (epochs, batch size, performance) for reproducibility.
- Extend `ids/inference_service.py` to load real weights, compute probabilities, and enforce attack-threshold triggers.

### Blockchain & Integration
- Implement access-control modifiers and PoV consensus hooks in both Solidity contracts; persist validator/device registries.
- Replace placeholder Hardhat tests with deployment and behavior checks (e.g., blacklist writes, alert propagation).
- Build a listener script in `scripts/` to consume `AlertRaised` events and call `blacklistIP` on the prevention contract.
- Wire the inference API to emit alerts via web3 client when threshold exceeded.

### Tooling & Ops
- Define docker-compose stack covering FastAPI, IPFS, Ganache/Besu, and listener services.
- Add CI-friendly lint/test tasks (pre-commit hooks, pytest, Hardhat tests) to guard regressions.
- Capture environment setup verification (command outputs, screenshots) per professor deliverables.

## Next-Phase Plan (1-2 Weeks)
1. **Data Pipeline Validation**: Fix feature-name mismatches, run preprocessing, and review class balance & scaler metadata.
2. **Model Baselines**: Train GRU and LSTM models first; record metrics, iterate on hyperparameters, and stage artifacts.
3. **Smart Contract Hardening**: Implement role-based modifiers, write unit tests, and validate with local Hardhat node.
4. **API <-> Blockchain Bridge**: Prototype FastAPI hook that posts to `AlertMessagePropagation`; draft listener for IPS updates.
5. **Documentation Update**: Reflect progress in `NEXT_STEPS.md`, embed evidence in `docs/notes.md`, and prepare diagrams.

## Risks & Dependencies
- TensorFlow training demands GPU/CPU resources; plan runtime accordingly and cache checkpoints.
- SMOTE on full CICDDoS2019 subsets is memory heavy; consider chunked balancing or dimensionality reduction if needed.
- Ganache-only setup may diverge from PoV requirements; evaluate Besu/Quorum options early if mandate changes.

---
_Status compiled by Codex to guide upcoming workstreams._
