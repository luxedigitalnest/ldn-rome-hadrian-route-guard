"""Read-only Rome Hadrian route and RPC consistency checks. No signing."""
import argparse, json, re, urllib.request
from decimal import Decimal, InvalidOperation
CHAIN=200010
API="https://bridge-api.devnet.romeprotocol.xyz/v1/routes"
RPC="https://hadrian.testnet.romeprotocol.xyz/"
SOURCES={"eip155:11155111","eip155:10143","eip155:80002","eip155:421614","eip155:84532","eip155:43113","eip155:11155420","solana:EtWTRABZaYq6iMfeYKouRu166VU2xqa1"}
def request(url, payload=None):
    body=None if payload is None else json.dumps(payload).encode()
    req=urllib.request.Request(url,data=body,headers={"Content-Type":"application/json","User-Agent":"LDN-Hadrian-Route-Guard/1.0"})
    with urllib.request.urlopen(req,timeout=12) as res:
        return json.load(res)
def chain_id(rpc_response):
    if rpc_response.get("error") or not isinstance(rpc_response.get("result"),str): raise ValueError("Invalid RPC result")
    if int(rpc_response["result"],16)!=CHAIN: raise ValueError("RPC chain mismatch")
    return CHAIN
def integer(s):
    if not isinstance(s,str) or not re.fullmatch(r"[0-9]+",s): raise ValueError("Invalid integer limits")
    return int(s)
def select_routes(payload):
    if not isinstance(payload.get("routes"),list): raise ValueError("Missing route list")
    accepted=[]; rejected=[]
    for r in payload["routes"]:
        if not isinstance(r,dict): rejected.append("malformed"); continue
        try:
            if str(r.get("romeChainId"))!=str(CHAIN): raise ValueError("wrong Rome chain")
            if r.get("status")!="active" or r.get("direction")!="to-rome" or r.get("asset")!="USDC": raise ValueError("not an active inbound USDC route")
            if r.get("sourceChainId") not in SOURCES: raise ValueError("unapproved source network")
            if r.get("decimals")!=6 or r.get("rail") not in {"cctp","solana"}: raise ValueError("unexpected token or rail")
            lo,hi=integer(r["limits"]["min"]),integer(r["limits"]["max"])
            if lo<=0 or hi<lo: raise ValueError("invalid limits")
            if not isinstance(r.get("speeds"),list) or not set(r["speeds"]) or not set(r["speeds"])<={"standard","fast"}: raise ValueError("invalid speeds")
            accepted.append({"source":r["sourceChainId"],"name":r.get("chainName"),"rail":r["rail"],"minimum":str(lo),"maximum":str(hi),"speeds":r["speeds"],"eta":r.get("eta",{})})
        except (ValueError,TypeError,KeyError) as e: rejected.append(str(e))
    return accepted,rejected
def validate_amount(amount,route):
    if not isinstance(amount,str) or not re.fullmatch(r"[0-9]+(?:\.[0-9]{1,6})?",amount): raise ValueError("Use a decimal amount with at most six fractional digits")
    units=int(Decimal(amount)*1000000)
    if not int(route["minimum"])<=units<=int(route["maximum"]): raise ValueError("Amount outside advertised route limits")
    return str(units)
def audit():
    chain_id(request(RPC,{"jsonrpc":"2.0","id":1,"method":"eth_chainId","params":[]}))
    routes,rejected=select_routes(request(API))
    if not routes: raise ValueError("No valid current Hadrian routes")
    return {"chainId":CHAIN,"testnet":True,"readOnly":True,"routes":routes,"excluded":len(rejected),"exclusionReasons":sorted(set(rejected))}
def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("--source");p.add_argument("--amount");args=p.parse_args()
    try:
        report=audit()
        if args.source or args.amount:
            if not args.source or args.amount is None: raise ValueError("Both --source and --amount are required")
            matches=[r for r in report["routes"] if r["source"]==args.source]
            if len(matches)!=1: raise ValueError("Source is missing or ambiguous")
            report["validatedAmountBaseUnits"]=validate_amount(args.amount,matches[0])
        print(json.dumps(report,indent=2)); return 0
    except (ValueError,OSError,KeyError,InvalidOperation) as e:
        print(json.dumps({"error":str(e),"readOnly":True})); return 1
if __name__=="__main__": raise SystemExit(main())
