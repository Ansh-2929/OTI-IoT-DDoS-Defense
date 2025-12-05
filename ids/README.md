# IDS Module TODOs

Follow the paper's Prevent-then-Detect phase 2. Suggested order:
1. Prototype preprocessing steps in `scripts/preprocess_dataset.py`.
2. Build experiments in `notebooks/ids_training.ipynb` for each model variant:
   - GRU
   - LSTM
   - Bi-LSTM
   - Bi-GRU
   - Stacked GRU (1, 2, 3 layers)
3. Export trained weights to `ids/models/<model_name>.h5` (or `.pt`).
4. Expose an inference API (FastAPI/Flask) that validators can call.
5. Connect alerts to the blockchain layer via web3 client.
