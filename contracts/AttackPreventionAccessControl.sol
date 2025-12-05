// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

/// @title Attack Prevention & Access Control Smart Contract (OTI-IoT Phase 1)
/// @notice Maintains registered IoT devices and blacklisted IPs to enforce Prevent-then-Detect loop.
contract AttackPreventionAccessControl {
    struct Device {
        address owner;
        string deviceId;
        string metadataCid; // IPFS CID for off-chain metadata
        bool active;
    }

    mapping(address => Device) public devices;
    mapping(bytes32 => bool) public blacklistedIPs; // hash(IP string) -> status

    event DeviceRegistered(address indexed deviceAddress, string deviceId, string metadataCid);
    event DeviceStatusUpdated(address indexed deviceAddress, bool active);
    event IPBlacklisted(string ipAddress, address indexed validator, string alertCid);

    modifier onlyRegistered(address deviceAddress) {
        require(devices[deviceAddress].owner != address(0), "Device not registered");
        _;
    }

    function registerDevice(address deviceAddress, string calldata deviceId, string calldata metadataCid) external {
        // TODO: restrict to Commissioner-OTI role (multi-sig or access control)
        devices[deviceAddress] = Device({owner: msg.sender, deviceId: deviceId, metadataCid: metadataCid, active: true});
        emit DeviceRegistered(deviceAddress, deviceId, metadataCid);
    }

    function setDeviceStatus(address deviceAddress, bool active)
        external
        onlyRegistered(deviceAddress)
    {
        // TODO: role checks and PoV consensus integration
        devices[deviceAddress].active = active;
        emit DeviceStatusUpdated(deviceAddress, active);
    }

    function blacklistIP(string calldata ipAddress, string calldata alertCid) external {
        // TODO: enforce validator-only (Butler-OTI) access
        bytes32 hashed = keccak256(abi.encodePacked(ipAddress));
        blacklistedIPs[hashed] = true;
        emit IPBlacklisted(ipAddress, msg.sender, alertCid);
    }

    function isBlacklisted(string calldata ipAddress) external view returns (bool) {
        return blacklistedIPs[keccak256(abi.encodePacked(ipAddress))];
    }
}
