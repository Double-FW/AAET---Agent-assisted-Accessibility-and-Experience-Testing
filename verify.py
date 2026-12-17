"""Check the checks. All evidence comes from a synthetic loopback service."""
from pathlib import Path
import json, subprocess,sys,tempfile
from assess import HERE, evaluate, decode
from drivers import Http,Gap
from quay import serve
doc=decode((HERE/'contract.json').read_text())
fault={'G01':'audit','G03':'audit','R01':'audit','R02':'relay','R03':'audit','S02':'audit',
       'X01':'operation','X03':'audit','X04':'relay'}
def require(ok,detail):
    if not ok:
        raise RuntimeError(str(detail))

def main():
    with tempfile.TemporaryDirectory() as tmp:
        for mode,want,code in [('clean','PASS',0),('fault','FAIL',1),('outage','INCONCLUSIVE',2)]:
            path=Path(tmp)/(mode+'.json')
            r=subprocess.run([sys.executable,str(HERE/'assess.py'),'--mode',mode,'--output',str(path)])
            require(r.returncode==code,(mode,r.returncode))
            rows=decode(path.read_text())['runs'][0]['results']
            require(len(rows)==24 and len({row['id'] for row in rows})==24,mode)
            for row in rows:
                require(row['status']==want,row)
                if mode=='fault':
                    require(row['reason'].startswith(fault.get(row['id'],'source')),row)
                if mode=='outage':
                    require(row['reason']=='transport_or_encoding',row)
        with serve('clean') as (base,ledger):
            # Run with and without the designated independent audit feed.
            for t,row in zip(doc['tests'],evaluate(doc,Http(base)),strict=True):
                require(row['status']==('INCONCLUSIVE' if 'audit' in t else 'PASS'),row)
            class WithoutDestination(Http):
                def follow(self,name,marker):
                    super().follow(name,'Unobserved destination')
            for t,row in zip(doc['tests'],evaluate(doc,WithoutDestination(base,ledger)),strict=True):
                require(row['status']==('INCONCLUSIVE' if t['actions'] else 'PASS'),row)
            # Three correctly formatted, plausible wrong replies and an invalid choice.
            a=Path(tmp)/'adapter.py'
            for code in ["out['Total']['values']=['GBP 25']","out['Total']['source']='different'",
                         "out['Extra']={'values':['private']}","out={}"]:
                a.write_text("""import sys,json
q=json.load(sys.stdin)
out={k:{'values':q['facts'][k],'source':q['source']+'#'+k} for k in q['fields']}
"""+code+"\nprint(json.dumps(out))\n")
                row=evaluate(dict(doc,tests=[doc['tests'][21]]),Http(base,ledger),a)[0]
                require(row['status']=='FAIL' and row['reason'].startswith('relay'),row)
            a.write_text("""print('{"choose":"Approve"}')""")
            row=evaluate(dict(doc,tests=[doc['tests'][13]]),Http(base,ledger),a)[0]
            require(row['status']=='FAIL' and row['reason']=='agent_outside_plan',row)
            a.write_text('raise SystemExit(5)')
            row=evaluate(dict(doc,tests=[doc['tests'][0]]),Http(base,ledger),a)[0]
            require(row['status']=='INCONCLUSIVE' and row['reason']=='agent_transport',row)
    print('Verified all 24 positive, 24 misleading and 24 unavailable cases, missing observers, landing markers and faulty agents.')
if __name__=='__main__':
    main()

