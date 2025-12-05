# CICDDoS2019 (03-11) Dataset Acquisition Guide

The experiments rely on the CICDDoS2019 dataset, specifically the 2019-03-11 (03-11) capture.

## Download Steps
1. Visit the Canadian Institute for Cybersecurity portal: <https://www.unb.ca/cic/datasets/ddos-2019.html>.
2. Request access if you have not already (requires filling out the usage agreement form).
3. Download the `03-11` zip archive. The files of interest are:
   - `Syn.csv`
   - `NetBIOS.csv`
   - `Portmap.csv`
   - `UDP.csv`
   - `UDPLag.csv`
4. Extract the CSVs into `data/raw/` inside this project.

## Verify
```
ls data/raw
# Expected output (order may vary)
NetBIOS.csv
Portmap.csv
Syn.csv
UDP.csv
UDPLag.csv
```

## Next
Run the preprocessing pipeline:
```
python scripts/preprocess_dataset.py --input data/raw --output data/processed --features configs/features_03_11.json
```
This will generate `train.csv`, `val.csv`, `test.csv`, and `metadata.json` in `data/processed/`.
