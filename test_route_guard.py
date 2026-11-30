import unittest
from route_guard import chain_id,select_routes,validate_amount
BASE={"romeChainId":"200010","status":"active","direction":"to-rome","asset":"USDC","sourceChainId":"eip155:11155111","decimals":6,"rail":"cctp","limits":{"min":"1","max":"100000000000"},"speeds":["standard","fast"]}
class GuardTests(unittest.TestCase):
    def test_correct_chain(self): self.assertEqual(chain_id({"result":"0x30d4a"}),200010)
    def test_wrong_chain(self):
        with self.assertRaises(ValueError): chain_id({"result":"0x1"})
    def test_rpc_error(self):
        with self.assertRaises(ValueError): chain_id({"error":{}})
    def test_valid(self): self.assertEqual(len(select_routes({"routes":[BASE]})[0]),1)
    def test_legacy_rejected(self): self.assertFalse(select_routes({"routes":[dict(BASE,romeChainId="121214")]})[0])
    def test_mainnet_rejected(self): self.assertFalse(select_routes({"routes":[dict(BASE,sourceChainId="eip155:1")]})[0])
    def test_inactive_rejected(self): self.assertFalse(select_routes({"routes":[dict(BASE,status="paused")]})[0])
    def test_outbound_rejected(self): self.assertFalse(select_routes({"routes":[dict(BASE,direction="from-rome")]})[0])
    def test_wrong_asset(self): self.assertFalse(select_routes({"routes":[dict(BASE,asset="ETH")]})[0])
    def test_wrong_decimals(self): self.assertFalse(select_routes({"routes":[dict(BASE,decimals=18)]})[0])
    def test_invalid_limits(self): self.assertFalse(select_routes({"routes":[dict(BASE,limits={"min":"10","max":"1"})]})[0])
    def test_amount_exact(self): self.assertEqual(validate_amount("1.234567",{"minimum":"1","maximum":"100000000"}),"1234567")
    def test_amount_invalid(self):
        for a in ["0","-1","0.0000001","1e3","1000","NaN"]:
            with self.subTest(a=a),self.assertRaises(ValueError): validate_amount(a,{"minimum":"1","maximum":"100000000"})
    def test_missing_routes(self):
        with self.assertRaises(ValueError): select_routes({})
if __name__=="__main__": unittest.main()
