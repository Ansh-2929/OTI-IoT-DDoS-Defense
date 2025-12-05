# """Placeholder FastAPI service for serving IDS predictions.

# Expose endpoint:
#     POST /predict
# Body:
#     {
#         "features": [ ... normalized feature vector ... ],
#         "metadata": {"source_ip": "...", "destination_ip": "..."}
#     }

# Response:
#     {
#         "label": "UDP",
#         "probabilities": {"BENIGN": 0.02, "UDP": 0.91, ...},
#         "timestamp": "..."
#     }

# Next steps:
# - Load trained models from `ids/models/`.
# - Support ensemble voting across multiple architectures.
# - Emit event/log for blockchain alert service when attack probability > threshold.
# """

# from __future__ import annotations

# from fastapi import FastAPI
# from pydantic import BaseModel

# app = FastAPI(title="OTI-IoT IDS Inference", version="0.1.0")


# class PredictionRequest(BaseModel):
#     features: list[float]
#     metadata: dict[str, str] | None = None


# class PredictionResponse(BaseModel):
#     label: str
#     probabilities: dict[str, float]
#     threshold_passed: bool


# @app.post("/predict", response_model=PredictionResponse)
# def predict(request: PredictionRequest) -> PredictionResponse:
#     # TODO: load real models and return inference results.
#     dummy_probs = {
#         "BENIGN": 0.5,
#         "Portmap": 0.1,
#         "NetBIOS": 0.1,
#         "MSSQL": 0.1,
#         "UDP": 0.1,
#         "SYN": 0.1,
#     }
#     return PredictionResponse(label="BENIGN", probabilities=dummy_probs, threshold_passed=False)

"""
Updated FastAPI service for serving IDS predictions.

Next steps:
- Support ensemble voting across multiple architectures.
- Emit event/log for blockchain alert service when attack probability > threshold.
"""

# from __future__ import annotations

# from fastapi import FastAPI
# from pydantic import BaseModel
# import tensorflow as tf  # Import TensorFlow
# import numpy as np      # Import NumPy

# # --- 1. DEFINE YOUR MODEL AND LABELS ---

# # This MUST match the order from preprocess_dataset.py
# LABEL_NAMES = [
#     "BENIGN",
#     "Portmap",
#     "NetBIOS",
#     "MSSQL",
#     "UDP",
#     "SYN"
# ]

# # This is your best-performing model
# MODEL_PATH = "ids/models/gru.keras"  # <-- !! CHANGE THIS !! to your best model (e.g., stacked_gru3.keras)

# # --- 2. LOAD THE MODEL ON STARTUP ---
# # This loads the model into memory only once when the server starts
# app = FastAPI(title="OTI-IoT IDS Inference", version="0.1.0")

# print(f"Loading model from {MODEL_PATH}...")
# model = tf.keras.models.load_model(MODEL_PATH)
# print("Model loaded successfully.")


# # --- 3. DEFINE THE REQUEST AND RESPONSE STRUCTURES ---

# class PredictionRequest(BaseModel):
#     features: list[float]
#     metadata: dict[str, str] | None = None


# class PredictionResponse(BaseModel):
#     label: str
#     probabilities: dict[str, float]
#     threshold_passed: bool


# # --- 4. UPDATE THE PREDICTION FUNCTION ---

# @app.post("/predict", response_model=PredictionResponse)
# def predict(request: PredictionRequest) -> PredictionResponse:
    
#     # Step A: Convert incoming feature list to a NumPy array
#     features_array = np.array(request.features, dtype=np.float32)

#     # Step B: Reshape the data for the RNN
#     # Your models were trained on 3D data: (batch_size, timesteps, num_features)
#     # We are predicting 1 sample, with 1 timestep, and N features.
#     # [1.0, 2.0, 3.0, ...] -> [[1.0, 2.0, 3.0, ...]] -> [[[1.0, 2.0, 3.0, ...]]]
#     features_3d = np.expand_dims(np.expand_dims(features_array, axis=0), axis=0)

#     # Step C: Get the raw probabilities from the model
#     probabilities = model.predict(features_3d)[0]  # Get the first (and only) prediction

#     # Step D: Find the highest probability label
#     prediction_index = np.argmax(probabilities)
#     predicted_label = LABEL_NAMES[prediction_index]
#     threshold_passed = (predicted_label != "BENIGN")

#     # Step E: Format the probabilities for the JSON response
#     probabilities_dict = {label: float(prob) for label, prob in zip(LABEL_NAMES, probabilities)}

#     # Return the REAL prediction
#     return PredictionResponse(
#         label=predicted_label,
#         probabilities=probabilities_dict,
#         threshold_passed=threshold_passed
#     )


"""
Updated FastAPI service for serving IDS predictions
AND raising blockchain alerts.
"""

# --- Make sure this is at the top of your file ---
from fastapi import FastAPI
from pydantic import BaseModel
import tensorflow as tf
import numpy as np
from web3 import Web3
import json  # <-- Make sure this is imported

# --- 2. ADD BLOCKCHAIN CONFIGURATION (Final Version) ---
GANACHE_URL = "http://127.0.0.1:7545"  # <-- Check your Ganache port
web3 = Web3(Web3.HTTPProvider(GANACHE_URL))

# This will be our validator account
VALIDATOR_ACCOUNT_ADDRESS = None 

if not web3.is_connected():
    print("!! ERROR: Web3 could not connect to Ganache.")
    print("!! Please ensure Ganache is running and the port is correct.")
    alert_contract = None # Set to None so app can still load
else:
    print("Web3 connected to Ganache.")
    
    try:
        # 1. Load the ABI from the artifact file directly
        abi_path = "contracts/artifacts/AlertMessagePropagation.sol/AlertMessagePropagation.json"
        with open(abi_path) as f:
            artifact = json.load(f)
            ALERT_CONTRACT_ABI = artifact["abi"] # Get just the 'abi' part

        # 2. Get the validator account directly from Ganache
        # This bypasses all address format/checksum/ENS bugs
        if web3.eth.accounts:
            VALIDATOR_ACCOUNT_ADDRESS = web3.eth.accounts[0]
            print(f"Using Ganache account: {VALIDATOR_ACCOUNT_ADDRESS}")
        else:
            print("!! FATAL ERROR: Ganache is connected, but no accounts are found.")
            
        # 3. Fix ONLY the contract address by converting its lowercase version
        raw_alert_addr = "0xc192cb6ecf3f144a669e6d7b0b80797396be6a9f" # <-- lowercase
        ALERT_CONTRACT_ADDRESS = web3.to_checksum_address(raw_alert_addr) # <-- Converted
        
        # 4. Load the contract
        alert_contract = web3.eth.contract(address=ALERT_CONTRACT_ADDRESS, abi=ALERT_CONTRACT_ABI)
        print("Smart contract loaded successfully.")

    except FileNotFoundError:
        print(f"!! FATAL ERROR: Could not find contract artifact at {abi_path}")
        print("!! Make sure you have compiled your contracts and the path is correct.")
        alert_contract = None
    except Exception as e:
        print(f"!! FATAL ERROR: Could not load smart contract: {e}")
        alert_contract = None # Set to None so app can still load

# --- 3. LOAD THE MODEL ON STARTUP ---
app = FastAPI(title="OTI-IoT IDS Inference", version="0.1.0")

# Define labels for the model
LABEL_NAMES = [
    "BENIGN",
    "Portmap",
    "NetBIOS",
    "MSSQL",
    "UDP",
    "SYN"
]

print(f"Loading model from ids/models/gru.keras...")
model = tf.keras.models.load_model("ids/models/gru.keras")
print("Model loaded successfully.")


# --- 4. DEFINE THE REQUEST AND RESPONSE STRUCTURES ---

class PredictionRequest(BaseModel):
    features: list[float]
    metadata: dict[str, str] | None = None

class PredictionResponse(BaseModel):
    label: str
    probabilities: dict[str, float]
    threshold_passed: bool


# --- 5. UPDATE THE PREDICTION FUNCTION ---
# This version explicitly passes the 'from' address

@app.post("/predict", response_model=PredictionResponse)
def predict(request: PredictionRequest) -> PredictionResponse:
    
    features_array = np.array(request.features, dtype=np.float32)
    features_3d = np.expand_dims(np.expand_dims(features_array, axis=0), axis=0)
    probabilities = model.predict(features_3d)[0]
    
    prediction_index = np.argmax(probabilities)
    predicted_label = LABEL_NAMES[prediction_index]
    threshold_passed = (predicted_label != "BENIGN")
    probabilities_dict = {label: float(prob) for label, prob in zip(LABEL_NAMES, probabilities)}

    # Check if an attack is detected AND if the contract was loaded
    if threshold_passed and alert_contract and VALIDATOR_ACCOUNT_ADDRESS:
        try:
            attacker_ip = "1.2.3.4" # Default IP
            if request.metadata and request.metadata.get("source_ip"):
                attacker_ip = request.metadata["source_ip"]
            
            print(f"Attack detected! Raising alert for IP: {attacker_ip}")
            
            # Send the transaction, explicitly stating who it is 'from'
            tx_hash = alert_contract.functions.raiseAlert(
                attacker_ip,
                [predicted_label], # The attack type
                ""                 # Optional IPFS CID
            ).transact({
                'from': VALIDATOR_ACCOUNT_ADDRESS  # <-- Using the address from web3.eth.accounts
            })
            
            print(f"Blockchain alert raised! TX Hash: {tx_hash.hex()}")

        except Exception as e:
            print(f"!! ERROR: Could not call smart contract: {e}")

    # Return the prediction
    return PredictionResponse(
        label=predicted_label,
        probabilities=probabilities_dict,
        threshold_passed=threshold_passed
    )