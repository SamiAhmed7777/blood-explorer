from blood_crypto_sdk.core import *

class Bridge:
    def __init__(self, identity, backend):
        self.identity = identity
        self.backend = backend

    def _anchor(self):
        try:
            actual, tip = self.backend.identity(), self.backend.tip()
        except OSError as e:
            raise ExplorerError(503, "backend unavailable") from e
        if actual != self.identity or not valid_tip(tip):
            raise ExplorerError(503, "backend identity or tip mismatch")
        return tip

    def block(self, key):
        if type(key) is int:
            if not 0 <= key <= 2**63-1:
                raise ExplorerError(400, "invalid height")
        elif not hash256(key):
            raise ExplorerError(400, "invalid hash")
        start = self._anchor()
        if "block" not in self.backend.capabilities:
            raise ExplorerError(501, "block lookup unsupported")
        if type(key) is int and key > start.height:
            raise ExplorerError(404, "height above current tip")
        try:
            block = self.backend.block(key)
        except OSError as e:
            raise ExplorerError(503, "backend unavailable") from e
        if self._anchor() != start:
            raise ExplorerError(409, "chain tip changed; retry")
        if block is None:
            # In this contract None means authoritative not-found only.
            raise ExplorerError(404, "block not found")
        if (not isinstance(block, dict) or not hash256(block.get("hash"))
            or type(block.get("height")) is not int
            or not 0 <= block["height"] <= start.height
            or (type(key) is int and block["height"] != key)
            or (isinstance(key, str) and block["hash"] != key)
            or (block["height"] == start.height and block["hash"] != start.hash)):
            raise ExplorerError(503, "malformed or disagreeing backend result")
        return {"chain": self.identity.coin, "network": self.identity.network,
                "anchor": {"height": start.height, "hash": start.hash},
                "block": {"height": block["height"], "hash": block["hash"]}}

