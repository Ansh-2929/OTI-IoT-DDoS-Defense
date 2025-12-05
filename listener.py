import time
from web3 import Web3
import json

# --- 1. CONFIGURATION ---
GANACHE_URL = "http://127.0.0.1:7545" # Check your Ganache port

# --- 2. LOAD CONTRACTS (ABIs and Addresses) ---
print("Listener starting... Connecting to Ganache.")
web3 = Web3(Web3.HTTPProvider(GANACHE_URL))
if not web3.is_connected():
    print("!! FATAL: Listener could not connect to Ganache. Exiting.")
    exit()
print("Listener connected to Ganache.")

try:
    # Load ABIs from files (Corrected Paths)
    with open("contracts/artifacts/AlertMessagePropagation.sol/AlertMessagePropagation.json") as f:
        alert_artifact = json.load(f)
        ALERT_CONTRACT_ABI = alert_artifact["abi"]

    with open("contracts/artifacts/AttackPreventionAccessControl.sol/AttackPreventionAccessControl.json") as f:
        ips_artifact = json.load(f)
        IPS_CONTRACT_ABI = ips_artifact["abi"]

    # Get the validator account directly from Ganache
    if web3.eth.accounts:
        VALIDATOR_ACCOUNT_ADDRESS = web3.eth.accounts[0]
        print(f"Using Ganache account: {VALIDATOR_ACCOUNT_ADDRESS}")
    else:
        print("!! FATAL ERROR: Ganache is connected, but no accounts are found.")
        exit()
        
    # Define raw lowercase addresses (from your deploy script)
    raw_alert_addr = "0xc192cb6ecf3f144a669e6d7b0b80797396be6a9f"
    raw_ips_addr = "0x57d739b82c85ab91c8dab5ff2b55061a4b2735f1" 
    
    # Convert them to the required checksum format
    ALERT_CONTRACT_ADDRESS = web3.to_checksum_address(raw_alert_addr)
    IPS_CONTRACT_ADDRESS = web3.to_checksum_address(raw_ips_addr)
    
    # Load contract objects
    alert_contract = web3.eth.contract(address=ALERT_CONTRACT_ADDRESS, abi=ALERT_CONTRACT_ABI)
    ips_contract = web3.eth.contract(address=IPS_CONTRACT_ADDRESS, abi=IPS_CONTRACT_ABI)
    
    print("Listener successfully loaded both smart contracts.")
    print(f"Alert Contract: {ALERT_CONTRACT_ADDRESS}")
    print(f"IPS Contract: {IPS_CONTRACT_ADDRESS}")


except Exception as e:
    print(f"!! FATAL: Error loading contracts: {e}. Exiting.")
    exit()

# --- 3. SET UP THE EVENT FILTER ---
#
#    THIS IS THE FIX
#    'from_block' must be all lowercase
#
event_filter = alert_contract.events.AlertRaised.create_filter(from_block='latest')
print("\n*** Listener is now running. Waiting for attack alerts... ***\n")

# --- 4. THE LISTENING LOOP ---
while True:
    try:
        for event in event_filter.get_new_entries():
            attacker_ip = event['args']['sourceIp']
            attack_type = event['args']['attackVectors'][0]
            
            print(f"---------------------------------------------------")
            print(f"!!! ALERT DETECTED (from blockchain event) !!!")
            print(f"    Attacker IP:   {attacker_ip}")
            print(f"    Attack Type: {attack_type}")
            print(f"    Action:        Calling IPS contract to blacklist this IP...")

            # Call the 'blacklistIP' function, explicitly passing 'from'
            tx_hash = ips_contract.functions.blacklistIP(
                attacker_ip,
                "" # Optional alert CID
            ).transact({
                'from': VALIDATOR_ACCOUNT_ADDRESS  # <-- Explicitly pass the 'from' address
            })
            
            print(f"    SUCCESS: IP {attacker_ip} blacklisted by IPS.")
            print(f"    IPS TX Hash: {tx_hash.hex()}")
            print(f"---------------------------------------------------")

    except Exception as e:
        print(f"Error in listener loop: {e}")
    
    time.sleep(2) # Poll for new events every 2 seconds