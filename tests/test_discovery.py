import unittest
from blood_explorer.reference import detect, ExplorerError, Evidence, RegistryEntry

GENESIS = "a"*64
BTC = Evidence(GENESIS, "main", "utxo-rpc", "b"*64)
LTC = Evidence("c"*64, "main", "utxo-rpc", "d"*64)
TRI_TEST = Evidence(GENESIS, "test", "utxo-rpc", "e"*64)
REGISTRY = [RegistryEntry("BTC", BTC), RegistryEntry("LTC", LTC),
            RegistryEntry("TRI", TRI_TEST)]

class Fixture:
    def __init__(self, evidence):
        self.evidence = evidence
    def discovery(self):
        return self.evidence

class DiscoveryTests(unittest.TestCase):
    def test_recognize_btc_ltc_without_coin_input(self):
        for evidence, coin in ((BTC, "BTC"), (LTC, "LTC")):
            self.assertEqual(detect(Fixture(evidence), REGISTRY).label, coin)
    def test_shared_genesis_network(self):
        self.assertEqual(detect(Fixture(TRI_TEST), REGISTRY).label, "TRI")
    def test_genesis_only_insufficient(self):
        self.assertEqual(detect(Fixture(Evidence(GENESIS, "main", "utxo-rpc")), REGISTRY).state, "generic")
    def test_unknown_compatible(self):
        self.assertEqual(detect(Fixture(Evidence("f"*64, "main", "utxo-rpc")), REGISTRY).state, "generic")
    def test_ambiguous(self):
        self.assertEqual(detect(Fixture(BTC), REGISTRY+[RegistryEntry("OTHER", BTC)]).state, "ambiguous")
    def test_unsupported_protocol(self):
        with self.assertRaises(ExplorerError) as e:
            detect(Fixture(Evidence(GENESIS, "main", "unsupported")), REGISTRY)
        self.assertEqual(e.exception.status, 501)
    def test_bad_genesis(self):
        with self.assertRaises(ExplorerError) as e:
            detect(Fixture(Evidence("not a hash", "main", "utxo-rpc")), REGISTRY)
        self.assertEqual(e.exception.status, 503)
