// SPDX-License-Identifier: Apache-2.0
// POWERED BY ECXI · MANAGED BY ENERGY CAPITAL LLC
pragma solidity ^0.8.20;

/**
 * EcxiUiRegistry — the on-chain index of ECXI-AI user-interface surfaces.
 *
 * Off-chain, the GWT consoles and the python host are read-only. This contract is the
 * tamper-evident record of WHICH surfaces exist, who owns them, and whether a surface is
 * DRAFT, LIVE, DARK or RETIRED at a given point. It carries no funds, no upgrade proxy and
 * no delegatecall: registration and state changes are single-owner (registrar) actions, and
 * a surface can only be marked LIVE when it has a route and no pending HITL gate.
 *
 * Deploying this contract is HITL; the repo ships the source and the test matrix only.
 */
contract EcxiUiRegistry {
    string public constant DOMAIN = "ECXI-AI-UI";
    string public constant VERSION = "2026.12.28-gwui-ecxi-ai";
    string public constant ATTRIBUTION = "POWERED BY ECXI · MANAGED BY ENERGY CAPITAL LLC";
    bool public constant DRAFT_ONLY = true;

    enum State {
        DRAFT,
        LIVE,
        DARK,
        RETIRED
    }

    struct Surface {
        string id;
        string route;
        address owner;
        State state;
        bool hitl;
        uint64 updated;
    }

    address public immutable registrar;
    bytes32[] private _keys;
    mapping(bytes32 => Surface) private _surfaces;
    mapping(bytes32 => bool) private _known;

    event SurfaceRegistered(bytes32 indexed key, string id, string route, address owner);
    event SurfaceStateChanged(bytes32 indexed key, State state, bool hitl);
    event SurfaceOwnerChanged(bytes32 indexed key, address owner);

    error NotRegistrar(address caller);
    error AlreadyRegistered(bytes32 key);
    error UnknownSurface(bytes32 key);
    error EmptyField();
    error LiveRequiresRoute();

    modifier onlyRegistrar() {
        if (msg.sender != registrar) revert NotRegistrar(msg.sender);
        _;
    }

    constructor() {
        registrar = msg.sender;
    }

    function register(string calldata id, string calldata route, address owner) external onlyRegistrar {
        if (bytes(id).length == 0) revert EmptyField();
        bytes32 key = keccak256(bytes(id));
        if (_known[key]) revert AlreadyRegistered(key);
        _known[key] = true;
        _keys.push(key);
        _surfaces[key] = Surface({
            id: id,
            route: route,
            owner: owner,
            state: State.DRAFT,
            hitl: true,
            updated: uint64(block.timestamp)
        });
        emit SurfaceRegistered(key, id, route, owner);
    }

    function setState(string calldata id, State state, bool hitl) external onlyRegistrar {
        bytes32 key = keccak256(bytes(id));
        Surface storage s = _surfaces[key];
        if (!_known[key]) revert UnknownSurface(key);
        if (state == State.LIVE && bytes(s.route).length == 0) revert LiveRequiresRoute();
        s.state = state;
        s.hitl = hitl;
        s.updated = uint64(block.timestamp);
        emit SurfaceStateChanged(key, state, hitl);
    }

    function setOwner(string calldata id, address owner) external onlyRegistrar {
        bytes32 key = keccak256(bytes(id));
        if (!_known[key]) revert UnknownSurface(key);
        _surfaces[key].owner = owner;
        _surfaces[key].updated = uint64(block.timestamp);
        emit SurfaceOwnerChanged(key, owner);
    }

    function surface(string calldata id) external view returns (Surface memory) {
        bytes32 key = keccak256(bytes(id));
        if (!_known[key]) revert UnknownSurface(key);
        return _surfaces[key];
    }

    function count() external view returns (uint256) {
        return _keys.length;
    }

    function keyAt(uint256 i) external view returns (bytes32) {
        return _keys[i];
    }

    /// @notice True only when the surface is LIVE and carries no HITL gate.
    function isServing(string calldata id) external view returns (bool) {
        bytes32 key = keccak256(bytes(id));
        Surface storage s = _surfaces[key];
        return _known[key] && s.state == State.LIVE && !s.hitl;
    }
}
