import json, subprocess, re, time, os
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from functools import lru_cache
pool=ThreadPoolExecutor(12)
def valid(a):
    if not re.fullmatch('[1-9A-HJ-NP-Za-km-z]{32,44}',a):return False
    n=0
    for c in a:n=n*58+'123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'.index(c)
    return (n.bit_length()+7)//8+len(a)-len(a.lstrip('1'))==32

@lru_cache(120)
def fetch(url,bucket):
    try:
        return json.loads(subprocess.check_output(['curl','-fs','--max-time','10','--max-filesize','5000000',url]))
    except (ValueError,subprocess.SubprocessError):return None

def scan(a):
    urls=['https://api.dexscreener.com/token-pairs/v1/solana/'+a,'https://api.rugcheck.xyz/v1/tokens/'+a+'/report','https://api.dexscreener.com/orders/v1/solana/'+a]
    jobs=[pool.submit(fetch,url,int(time.time()/45)) for url in urls]
    pairs,r,o=[j.result() for j in jobs]
    ps=[p for p in pairs if p.get('chainId')=='solana' and p.get('baseToken',{}).get('address')==a] if isinstance(pairs,list) else []
    ps.sort(key=lambda p:(p.get('liquidity') or {}).get('usd') or 0,reverse=True)
    if not isinstance(r,dict) or r.get('mint')!=a:r={}
    for p in ps:
        p["lock"]=next(((m.get("lp") or {}).get("lpLockedPct") for m in r.get("markets") or [] if m.get("pubkey")==p.get("pairAddress")),None)
    orders=[i for i in o['orders'] if i.get('tokenAddress')==a and i.get('chainId')=='solana'] if isinstance(o,dict) and isinstance(o.get('orders'),list) else None
    return dict(pairs=ps,r={k:r[k] for k in 'token tokenMeta topHolders risks score_normalised totalHolders rugged graphInsidersDetected detectedAt creator transferFee'.split() if k in r},orders=orders)
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path=='/':
            data=Path(__file__).with_name('index.html').read_bytes()
            mime='text/html; charset=utf-8'
        elif self.path.startswith('/scan/') and valid(self.path[6:]):
            data=json.dumps(scan(self.path[6:])).encode()
            mime='application/json'
        else:return self.send_error(400)
        self.send_response(200)
        self.send_header('Content-Type',mime)
        self.send_header('Content-Length',str(len(data)))
        self.send_header('Cache-Control','no-store')
        self.end_headers()
        self.wfile.write(data)
if __name__=='__main__':ThreadingHTTPServer(('0.0.0.0',int(os.getenv('PORT',8000))),Handler).serve_forever()
