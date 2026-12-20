import unittest
from unittest.mock import patch
import server

MINT = 'EKpQGSJtjMFqKZ9KQanSqYXRcF8fBopzLHYxdM65zcjm'

class Scanner(unittest.TestCase):
    def test_address(self):
        self.assertTrue(server.valid(MINT))
        for bad in ['0'*44, '1'*33, '../', MINT+' ']:
            self.assertFalse(server.valid(bad))

    @patch('server.fetch', return_value=None)
    def test_outage(self, fetch):
        self.assertEqual(server.scan(MINT), dict(pairs=[], r={}, orders=None))

    def test_exact_match(self):
        def pair(a, value):
            return dict(chainId='solana', baseToken=dict(address=a), liquidity=dict(usd=value), pairAddress=str(value))
        def fake(url, bucket):
            if 'token-pairs' in url:
                return [pair(MINT.lower(),100),pair(MINT,1),pair(MINT,2)]
            if 'rugcheck' in url:
                return dict(mint=MINT.lower(),score_normalised=5)
            return dict(orders=[])
        with patch('server.fetch', fake):
            result=server.scan(MINT)
        self.assertEqual([p['pairAddress'] for p in result['pairs']],['2','1'])
        self.assertFalse(result['r'])
