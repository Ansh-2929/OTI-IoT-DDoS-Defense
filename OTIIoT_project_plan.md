# OTI-IoT Project Guide (Professor-Friendly)

## Quick Brief
- **Reference Paper:** `OTIIoT-A-Blockchainbased-Operational-Threat-Intelligence-Framework-for-Multivector-DDoS-Attacks_20.pdf`
- **Project Aim:** Build a demo showing how a consortium blockchain plus deep-learning IDS models can **stop** and **detect** multi-vector DDoS attacks against IoT networks.
- **Core Idea:** Run a “Prevent-then-Detect” loop. First block suspicious devices with an IPS smart contract, then confirm attacks with trained IDS models, and finally share alerts across every validator through the blockchain.

## Key Words (Keep Using Them)
- **Multi-vector DDoS** – attacker mixes many attack types at once.
- **Operational Threat Intelligence (OTI)** – fast, actionable warnings (who attacked, how, what to do).
- **IDS / IPS** – IDS spots bad traffic, IPS blocks it immediately.
- **Proof of Voting (PoV)** – the consensus method validators use to agree on blocks.
- **IPFS** – InterPlanetary File System, off-chain storage for large IoT files.
- **Validators / Fog Nodes** – powerful gateways that run the blockchain and the IDS models.

## Flow Diagram (Explain This Slide)
```mermaid
flowchart TD
    A[IoT device asks for service] --> B[Gateway forwards request]
    B --> C[Validator / Fog node]
    C --> D[(Blockchain ledger)]
    C --> E[(IPFS storage)]
    C --> F[IDS models: LSTM / GRU / Bi-LSTM / Bi-GRU / Stacked GRU]
    F -->|Looks safe| C
    F -->|Attack spotted| G[Alert transaction]
    G --> D
    D --> H[PoV consensus confirms block]
    H --> I[All validators update IPS rules]
    I --> J[IPS smart contract blocks bad IP]
    J --> K[Attacker traffic denied]
    C --> L[Legitimate traffic allowed]
```

## Big Picture Layers
1. **Layer 1 – IoT Sensing:** Sensors, wearables, smart appliances. Easy to hack, low power.
2. **Layer 2 – Communication:** Gateways (Wi-Fi, Zigbee, BLE, LoRa, etc.) moving data to fog nodes.
3. **Layer 3 – Fog + Blockchain:** Fog servers act as validators. They run PoV consensus, smart contracts, IDS models, and talk to IPFS.

## What You Must Build
### 1. Device & Data Setup
- Register IoT devices and validator nodes on the blockchain; store metadata on-chain and in IPFS.
- Collect or replay IoT traffic (CICDDoS2019 03-11 dataset) to match the paper.
- Upload raw files to IPFS; keep the CID (content ID) in the blockchain for later checking.

### 2. Prevent Phase (IPS Smart Contract)
- Contract keeps a list of registered devices and malicious IP addresses.
- When an alert comes in, add the attacker to the blacklist and block future requests.
- Use PoV consensus so more than half of the validators must agree before a block becomes final.

### 3. Detect Phase (IDS Models)
- Train six variants: GRU, LSTM, Bi-LSTM, Bi-GRU, Stacked GRU (1–3 layers).
- Training steps simplified:
  1. Merge all CSVs from the dataset.
  2. Clean missing/duplicate rows.
  3. Normalize numbers to 0–1.
  4. Label the traffic (Benign, Portmap, NetBIOS, MSSQL, SYN, UDP).
  5. Balance the classes with MLSMOTE so the models do not ignore Benign traffic.
  6. Split 70% train, 20% validation, 10% test.
- Trigger alert when predicted attack probability > 0.5.

### 4. Feedback Loop
- IDS sends an alert transaction → blockchain logs it → IPS smart contract blocks the source.
- All validators subscribe to alert events and mirror the blocklist instantly.

## Tools (Mention These)
- **Programming:** Python (IDS + preprocessing), Solidity (smart contracts), Node.js or Python web3 clients.
- **Blockchain Sandbox:** Ganache for development; mention go-ethereum or Hyperledger Besu as future-ready options.
- **Smart Contract Toolkit:** Truffle or Hardhat, plus Mocha/Chai unit tests.
- **Machine Learning:** TensorFlow/Keras or PyTorch, pandas, scikit-learn, imbalanced-learn (MLSMOTE).
- **Storage:** IPFS CLI or desktop client for pinning data.
- **Automation (optional but strong):** Docker Compose, Prometheus + Grafana dashboards.

## Suggested Semester Timeline
| Weeks | Focus | Output |
|-------|-------|--------|
| 1–2 | Understand paper + set up tools | Project repo, architecture sketch |
| 3–4 | Clean and balance dataset | Preprocessing scripts, dataset report |
| 5–6 | Train IDS models | Saved weights, confusion matrices |
| 7–8 | Write & test smart contracts | Contract code + Mocha/Chai tests |
| 9–11 | Integrate IDS + blockchain + IPFS | Running prototype on laptop |
| 12–13 | Attack simulations & metrics | Demo logs, graphs |
| 14–15 | Documentation & slides | Flow diagram, final report |
| 16 | Practice demo & viva prep | Slide deck, video demo |

## Checklist Before Meeting Professor
- [ ] Flow diagram ready (Mermaid above or convert to PowerPoint/Canva).
- [ ] Component list explaining IDS, IPS, PoV, IPFS.
- [ ] Dataset plan (how CICDDoS2019 is balanced and used).
- [ ] Demo storyline: normal traffic → attack appears → alert raised → blocklist updates → attack denied.
- [ ] Risk table + mitigation ideas (slow IDS, contract bugs, IPFS offline).
- [ ] Future improvement ideas (IoT authentication layer, Hyperledger integration, adaptive mitigation).

## Questions to Discuss with Professor
1. **Scope:** full simulation vs. real IoT hardware?
2. **Blockchain Choice:** Is Ganache acceptable for grading, or upgrade to Besu/GoQuorum?
3. **Evaluation Metrics:** Which ones have to be shown (accuracy, detection time, prevention rate)?
4. **Extensions:** Add lightweight authentication or focus strictly on prevention + detection?
5. **Report Format:** Preferred layout for final thesis and viva slides?

## Presentation Tips
- Start with the problem: “Multi-vector DDoS attacks rose by 417% in Q1 2023.”
- Explain the loop: “Prevent first with IPS, confirm with IDS, share alerts via blockchain.”
- Use the flow diagram to tell the story.
- Show planned graphs for detection accuracy, block validation time, prevention rate.
- Close with limitations (no device authentication yet) and future upgrades.

---
*Plain-language walkthrough based on the official PDF. Ready to show and adapt during professor reviews.*
