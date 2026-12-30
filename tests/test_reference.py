import unittest
from blood_explorer.reference import Bridge, ExplorerError, Identity, Tip

EXPECTED = Identity("BTC", "regtest", "a"*64)

class Fixture:
    capabilities = {"block"}
    def __init__(self):
        self.chain = EXPECTED
        self.current_tip = Tip(4, "b"*64)
        self.result = {"height": 4, "hash": "b"*64}
        self.reorg = False
        self.unavailable = False
    def identity(self):
        return self.chain
    def tip(self):
        return self.current_tip
    def block(self, key):
        if self.unavailable:
            raise OSError("unavailable")
        if self.reorg:
            self.current_tip = Tip(4, "c"*64)
        return self.result

class ContractTests(unittest.TestCase):
    def setUp(self):
        self.fixture = Fixture()
        self.bridge = Bridge(EXPECTED, self.fixture)
    def err(self, status, key=4):
        with self.assertRaises(ExplorerError) as e:
            self.bridge.block(key)
        self.assertEqual(e.exception.status, status)
    def test_block_height(self):
        out = self.bridge.block(4)
        self.assertEqual(out["anchor"]["hash"], "b"*64)
        self.assertEqual(out["chain"], "BTC")
    def test_block_hash(self):
        self.assertEqual(self.bridge.block("b"*64)["block"]["height"], 4)
    def test_same_genesis_wrong_network(self):
        self.fixture.chain = Identity("BTC", "main", EXPECTED.genesis)
        self.err(503)
    def test_same_genesis_wrong_coin(self):
        self.fixture.chain = Identity("LTC", "regtest", EXPECTED.genesis)
        self.err(503)
    def test_reorg_same_height(self):
        self.fixture.reorg = True
        self.err(409)
    def test_bad_keys(self):
        for key in (True, -1, 2**63, "", "file://etc", "f"*65, "G"*64):
            self.err(400, key)
    def test_unsupported(self):
        self.fixture.capabilities = set()
        self.err(501)
    def test_absent(self):
        self.fixture.result = None
        self.err(404)
    def test_unavailable(self):
        self.fixture.unavailable = True
        self.err(503)
    def test_wrong_hash(self):
        self.fixture.result["hash"] = "d"*64
        self.err(503)
    def test_wrong_height(self):
        self.fixture.result["height"] = 3
        self.err(503)
    def test_above_tip(self):
        self.err(404, 5)

if __name__ == "__main__":
    unittest.main()
