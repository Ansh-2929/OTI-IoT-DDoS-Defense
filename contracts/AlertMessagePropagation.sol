// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

/// @title Alert Message Generation & Propagation (OTI-IoT Phase 2)
/// @notice Validators broadcast detected multi-vector DDoS alerts; IPS listens and blocks offenders.
contract AlertMessagePropagation {
    struct Alert {
        address validator;
        string sourceIp;
        string[] attackVectors; // e.g., ["Portmap", "UDP"]
        string evidenceCid; // IPFS CID for supporting data (logs, model output)
        uint256 timestamp;
    }

    Alert[] public alerts;

    event AlertRaised(uint256 indexed alertId, address indexed validator, string sourceIp, string[] attackVectors, string evidenceCid);

    function raiseAlert(
        string calldata sourceIp,
        string[] calldata attackVectors,
        string calldata evidenceCid
    ) external returns (uint256 alertId) {
        // TODO: restrict callers to registered validators (Butler-OTI / Commissioner-OTI)
        alerts.push(Alert({
            validator: msg.sender,
            sourceIp: sourceIp,
            attackVectors: attackVectors,
            evidenceCid: evidenceCid,
            timestamp: block.timestamp
        }));
        alertId = alerts.length - 1;
        emit AlertRaised(alertId, msg.sender, sourceIp, attackVectors, evidenceCid);
    }

    function getAlert(uint256 alertId) external view returns (Alert memory) {
        require(alertId < alerts.length, "Alert does not exist");
        return alerts[alertId];
    }

    function totalAlerts() external view returns (uint256) {
        return alerts.length;
    }
}
