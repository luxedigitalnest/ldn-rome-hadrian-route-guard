import json, time
from pathlib import Path
from web3 import Web3
w=Web3(Web3.HTTPProvider('http://127.0.0.1:18545',request_kwargs={'timeout':4}))
for i in range(25):
    if w.is_connected(): break
    time.sleep(.2)
assert w.is_connected() and w.eth.chain_id==200010, 'wrong local chain'
abi=json.loads(Path('build/HadrianEvidence.abi').read_text(encoding='utf-8-sig'))
bytecode='0x'+Path('build/HadrianEvidence.bin').read_text().strip()
a,b=w.eth.accounts[:2]
assert a!=b
factory=w.eth.contract(abi=abi,bytecode=bytecode)
receipt=w.eth.wait_for_transaction_receipt(factory.constructor().transact({'from':a}),timeout=10)
assert receipt.status==1 and receipt.contractAddress and len(w.eth.get_code(receipt.contractAddress))>0
print('PASS: deployed on local Hadrian chain with nonempty runtime bytecode')
c=w.eth.contract(address=receipt.contractAddress,abi=abi)
assert c.functions.HADRIAN_CHAIN().call()==200010
print('PASS: chain constant')
d=w.keccak(text='ldn-hadrian-local-test-evidence-v1')
assert c.functions.recordedAt(a,d).call()==0
assert c.functions.recordedAt(b,d).call()==0
print('PASS: empty initial state')
def reverted(fn, sender):
    try: fn.call({'from':sender})
    except Exception as e:
        if 'revert' in str(e).lower() or '0x' in str(e).lower(): return
        raise
    raise AssertionError('Expected revert')
reverted(c.functions.record(bytes(32)),a)
print('PASS: rejects zero digest')
r=w.eth.wait_for_transaction_receipt(c.functions.record(d).transact({'from':a}),timeout=10)
assert r.status==1
stamp=c.functions.recordedAt(a,d).call()
assert stamp==w.eth.get_block(r.blockNumber).timestamp and stamp>0
print('PASS: records exact block timestamp')
e=c.events.EvidenceRecorded().process_receipt(r)
assert len(e)==1 and e[0]['args']['reporter']==a and e[0]['args']['digest']==d and e[0]['args']['recordedAt']==stamp
print('PASS: correct event')
reverted(c.functions.record(d),a)
assert c.functions.recordedAt(a,d).call()==stamp
print('PASS: rejects duplicate and preserves original timestamp')
assert c.functions.recordedAt(b,d).call()==0
r2=w.eth.wait_for_transaction_receipt(c.functions.record(d).transact({'from':b}),timeout=10)
assert r2.status==1 and c.functions.recordedAt(b,d).call()>0 and c.functions.recordedAt(a,d).call()==stamp
print('PASS: independent reporter namespace')
assert all(x.get('stateMutability')!='payable' for x in abi)
print('PASS: ABI has no payable entry')
print('9/9 local contract checks passed')
