// SPDX-License-Identifier: Apache-2.0
// POWERED BY ECXI · MANAGED BY ENERGY CAPITAL LLC
pragma solidity ^0.8.20;

/**
 * ReversedCaseRegistry — tamper-evident record of ECXI property-teardown cases.
 *
 * The reversed lane (python `ai.ecxi.gwui.reversed`) renders a case from a register on disk.
 * This contract is the part that cannot be edited after the fact: for each case it stores the
 * sha256 of the register, the publisher domain, the capture timestamp and the lawful door the
 * capture used. It carries no funds, no proxy, no delegatecall.
 *
 * Two rules are enforced in code because they are the ones that get bent in practice:
 *   - a case can only be recorded with a lawful door (PASSIVE_GET / REGISTRY / CT / ARCHIVE /
 *     WHOIS); there is no "active-probe" door to select;
 *   - a case can only be marked ATTESTED when its digest is non-zero — an empty digest is the
 *     signature of a teardown nobody actually ran.
 *
 * Deploying is HITL; the repo ships source plus a shape test only.
 */
contract ReversedCaseRegistry {
    string public constant DOMAIN = "ECXI-OSINT-REVERSED";
    string public constant VERSION = "2026.12.28-gwui-ecxi-ai";
    string public constant ATTRIBUTION = "POWERED BY ECXI · MANAGED BY ENERGY CAPITAL LLC";
    bool public constant DRAFT_ONLY = true;

    enum Door {
        NONE,
        PASSIVE_GET,
        REGISTRY,
        CT,
        ARCHIVE,
        WHOIS
    }

    enum State {
        DRAFT,
        ATTESTED,
        SUPERSEDED
    }

    struct Case_ {
        bytes32 caseId;    // keccak256 of the case id string
        bytes32 digest;    // sha256 of REGISTER-<case>.json as captured
        string publisher;  // domain of the property that was torn down
        Door door;
        State state;
        uint64 captured;
        uint64 updated;
    }

    address public immutable registrar;
    bytes32[] private _keys;
    mapping(bytes32 => Case_) private _cases;
    mapping(bytes32 => bool) private _known;

    event CaseRecorded(bytes32 indexed key, string publisher, Door door, bytes32 digest);
    event CaseStateChanged(bytes32 indexed key, State state);

    error NotRegistrar(address caller);
    error AlreadyRecorded(bytes32 key);
    error UnknownCase(bytes32 key);
    error EmptyField();
    error LawfulDoorRequired();
    error AttestRequiresDigest();

    modifier onlyRegistrar() {
        if (msg.sender != registrar) revert NotRegistrar(msg.sender);
        _;
    }

    constructor() {
        registrar = msg.sender;
    }

    function keyOf(string calldata caseId) public pure returns (bytes32) {
        return keccak256(bytes(caseId));
    }

    /// @notice Record a teardown. Digest is the sha256 of the register file.
    function record(string calldata caseId, string calldata publisher, Door door, bytes32 digest)
        external
        onlyRegistrar
        returns (bytes32 key)
    {
        if (bytes(caseId).length == 0 || bytes(publisher).length == 0) revert EmptyField();
        if (door == Door.NONE) revert LawfulDoorRequired();
        key = keyOf(caseId);
        if (_known[key]) revert AlreadyRecorded(key);
        _known[key] = true;
        _keys.push(key);
        _cases[key] = Case_({
            caseId: key,
            digest: digest,
            publisher: publisher,
            door: door,
            state: State.DRAFT,
            captured: uint64(block.timestamp),
            updated: uint64(block.timestamp)
        });
        emit CaseRecorded(key, publisher, door, digest);
    }

    /// @notice Promote DRAFT -> ATTESTED. Refuses a zero digest.
    function attest(string calldata caseId) external onlyRegistrar {
        bytes32 key = keyOf(caseId);
        if (!_known[key]) revert UnknownCase(key);
        if (_cases[key].digest == bytes32(0)) revert AttestRequiresDigest();
        _cases[key].state = State.ATTESTED;
        _cases[key].updated = uint64(block.timestamp);
        emit CaseStateChanged(key, State.ATTESTED);
    }

    /// @notice Mark a case superseded by a newer capture (the digest stays visible).
    function supersede(string calldata caseId) external onlyRegistrar {
        bytes32 key = keyOf(caseId);
        if (!_known[key]) revert UnknownCase(key);
        _cases[key].state = State.SUPERSEDED;
        _cases[key].updated = uint64(block.timestamp);
        emit CaseStateChanged(key, State.SUPERSEDED);
    }

    function caseCount() external view returns (uint256) {
        return _keys.length;
    }

    function get(string calldata caseId) external view returns (Case_ memory) {
        bytes32 key = keyOf(caseId);
        if (!_known[key]) revert UnknownCase(key);
        return _cases[key];
    }

    function isAttested(string calldata caseId) external view returns (bool) {
        bytes32 key = keyOf(caseId);
        return _known[key] && _cases[key].state == State.ATTESTED;
    }

    function listKeys() external view returns (bytes32[] memory) {
        return _keys;
    }
}
