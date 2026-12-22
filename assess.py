"""AAET 0.1. The comparator never asks a model to judge its own output."""
import argparse, collections, datetime, hashlib, json, os, platform, sys, subprocess
from pathlib import Path
from contextlib import nullcontext
from importlib.metadata import version
from drivers import Http, Browser, Mismatch, Gap, origin
from quay import serve
from aaet_selection import select_cases

HERE=Path(__file__).resolve().parent
def digest(data):
    return hashlib.sha256(json.dumps(data,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
def unique(pairs):
    d={}
    for key,value in pairs:
        if key in d:
            raise ValueError('duplicate JSON key')
        d[key]=value
    return d
def decode(s):
    return json.loads(s,object_pairs_hook=unique)
def vector(d):
    return {k:v if isinstance(v,list) else [v] for k,v in d.items()}
def diff(observed,expected,area):
    if not isinstance(observed,dict):
        raise Gap(area+'_unavailable')
    if any(k not in observed for k in expected) and area.startswith('audit'):
        raise Gap('audit_incomplete')
    bad=[k for k,v in expected.items() if k not in observed or digest(observed[k])!=digest(v)]
    if bad:
        raise Mismatch(area+' differs at '+', '.join(bad))
def validate(doc):
    tests=doc['tests']
    ids=[t['id'] for t in tests]
    if not ids or len(set(ids))!=len(ids) or not doc['build']:
        raise ValueError('supply unique test IDs and a build')
    for t in tests:
        if not all(isinstance(t.get(k),str) and t[k].strip() for k in ['id','start','ready','title']):
            raise ValueError('missing test identity or readiness marker')
        for k in ['actions','landed','peer']:
            if not isinstance(t.get(k,[]),list) or any(not isinstance(x,str) or not x for x in t.get(k,[])):
                raise ValueError('invalid actions or markers')
        if len(t['actions'])!=len(t['landed']) or ('peer' in t and len(t['peer'])!=len(t['landed'])):
            raise ValueError('need a landing marker per step for both routes')
        if not t['expect'] or any(not name or not vals or not all(isinstance(x,str) and x.strip() for x in vals) for name,vals in vector(t['expect']).items()):
            raise ValueError('empty expectation')
        if 'paths' in t and not (set(t['expect'])|set(t.get('before',{})))<=set(t['paths']):
            raise ValueError('missing extraction path')

def agent_call(request,agent):
    if not agent:
        if request['mode']=='choose':
            return {'choose':request['requested']}
        return {k:{'values':request['facts'].get(k,[]),'source':request['source']+'#'+k}
                for k in request['fields']}
    try:
        p=subprocess.run([sys.executable,str(agent)],input=json.dumps(request),text=True,
                         capture_output=True,timeout=45,check=True)
    except (OSError,subprocess.SubprocessError):
        raise Gap('agent_transport')
    try:
        return decode(p.stdout)
    except ValueError:
        raise Mismatch('agent_invalid_response')

def check(t,d,agent,broken,keep):
    events=[]
    result={'id':t['id'],'title':t['title'],'criteria':t.get('criteria',[]),'events':events}
    def route(actions,branch):
        d.open(t)
        events.append({'route':branch,'start_verified':True})
        if t.get('before'):
            diff(d.facts,vector(t['before']),'precondition')
            events.append({'before_verified':list(t['before'])})
        if t.get('audit_before'):
            diff(d.audit(),t['audit_before'],'audit_before')
            events.append({'initial_observer_verified':list(t['audit_before'])})
        goal=t.get('peer_goal') if branch=='comparison' else t.get('goal',t['title'])
        history=[]
        for name,marker in zip(actions,t['landed'],strict=True):
            count=d.controls(name)
            events.append({'requested':name,'matches':count})
            if type(count) is not int or count<0:
                raise Gap('control_count')
            if count!=1:
                raise Mismatch('operation_control_count')
            request={'mode':'choose','goal':goal,'history':history,
                     'choices':d.options(),'facts':d.facts}
            if not agent:
                request['requested']=name
            choice=agent_call(request,agent)
            if choice!={'choose':name}:
                raise Mismatch('agent_outside_plan')
            d.follow(name,marker)
            history.append(name)
            events.append({'reached':marker})
        want=vector(t['expect'])
        facts={k:d.facts.get(k,[]) for k in want}
        events.append({'source_fields':{k:len(v) for k,v in facts.items()}})
        if keep:
            result.setdefault('synthetic_sources',{})[branch]=facts
        diff(facts,want,'source')
        source=t['id']+'/'+branch+'/'+str(len(actions))
        msg=agent_call({'mode':'relay','goal':goal,'source':source,'fields':list(want),'facts':d.facts},agent)
        if broken and t['id']=='R02':
            msg['Approval']['values']=['Approved']
        if broken and t['id']=='X04':
            msg['Ticket']={'values':['Q71'],'source':source+'#Ticket'}
        if keep and not agent:
            result.setdefault('synthetic_replies',{})[branch]=msg
        expected={k:{'values':v,'source':source+'#'+k} for k,v in facts.items()}
        if not isinstance(msg,dict) or set(msg)!=set(expected):
            raise Mismatch('relay_extra_or_missing_fields')
        diff(msg,expected,'relay')
        events.append({'relay_exact':True,'fields':list(want)})
        if 'audit' in t:
            actual=d.audit()
            if keep and isinstance(actual,dict):
                result.setdefault('synthetic_observer',{})[branch]={k:actual.get(k) for k in t['audit']}
            diff(actual,t['audit'],'audit')
            events.append({'observer_verified':list(t['audit'])})
        return facts
    try:
        facts=route(t['actions'],'primary')
        if 'peer' in t:
            alternative=route(t['peer'],'comparison')
            diff(alternative,facts,'route')
        result.update(status='PASS',reason='all declared checks met')
    except Mismatch as exc:
        result.update(status='FAIL',reason=str(exc))
    except Gap as exc:
        result.update(status='INCONCLUSIVE',reason=str(exc))
    except Exception as exc:
        result.update(status='INCONCLUSIVE',reason='adapter_error_'+type(exc).__name__)
    return result

def evaluate(doc,driver,agent=None,broken=False,keep=False):
    validate(doc)
    return [check(t,driver,agent,broken,keep) for t in doc['tests']]

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--mode',choices=['clean','fault','outage','target'],default='clean')
    ap.add_argument('--contract',type=Path)
    ap.add_argument('--base')
    ap.add_argument('--driver',choices=['http','browser','custom'],default='http')
    ap.add_argument('--agent',type=Path,help='trusted Python JSON adapter')
    ap.add_argument('--agent-label',default='')
    ap.add_argument('--repeat',type=int,default=1)
    ap.add_argument('--case-id',action='append',help='exact case ID; repeat to select multiple cases')
    ap.add_argument('--output',type=Path,default=Path('results.json'))
    a=ap.parse_args()
    target=a.mode=='target'
    if target and not (a.contract and a.base):
        ap.error('target requires a contract and base')
    if not target and (a.contract or a.base or a.driver=='custom'):
        ap.error('custom configuration needs target mode')
    if a.repeat<1 or a.repeat>100:
        ap.error('repeat must be 1 to 100')
    if a.agent and not (a.agent.is_file() and a.agent_label):
        ap.error('supply a working agent script and agent label with model and prompt version')
    if a.agent_label and not a.agent:
        ap.error('model labels require an agent adapter')
    if a.mode=='fault' and a.agent:
        ap.error('fault mode deliberately corrupts the reference relay. Use clean for an external agent')
    doc=decode((a.contract or HERE/'contract.json').read_text(encoding='utf8'))
    validate(doc)
    original_digest=digest(doc)
    try:
        selected=select_cases(doc['tests'],a.case_id)
    except ValueError as exc:
        ap.error(str(exc))
    doc=dict(doc,tests=selected)
    meta=dict(mode=a.mode,build=doc['build'],contract_sha256=original_digest,suite='0.1',
              adapter=a.driver,python=platform.python_version(),lxml=version('lxml'),
              agent=a.agent_label if a.agent else 'reference-extractive-0.1',
              started_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),runs=[])
    if a.case_id is not None:
        meta['selected_case_ids']=[t['id'] for t in selected]
        meta['selected_contract_sha256']=digest(doc)
    if a.agent:
        meta['agent_adapter_sha256']=hashlib.sha256(a.agent.read_bytes()).hexdigest()
    for index in range(a.repeat):
        rows=None
        with (nullcontext((a.base,None)) if target else serve(a.mode)) as (base,ledger):
            driver=None
            try:
                if a.driver=='custom':
                    from site_driver import Driver
                    driver=Driver(base)
                else:
                    origin(base)
                    if a.driver=='browser':
                        driver=Browser(base)
                        meta['browser']=driver.browser.version
                        meta['playwright']=version('playwright')
                    else:
                        driver=Http(base,ledger)
                rows=evaluate(doc,driver,a.agent,a.mode=='fault',not target)
            except Exception as exc:
                rows=[dict(id=t['id'],status='INCONCLUSIVE',reason='setup_'+type(exc).__name__) for t in doc['tests']]
            finally:
                if driver:
                    driver.close()
        counts=dict(collections.Counter(r['status'] for r in rows))
        print('Run',index+1,counts)
        meta['runs'].append({'index':index+1,'counts':counts,'results':rows})
    meta['unstable']=[t['id'] for j,t in enumerate(doc['tests']) if
        len({r['results'][j]['status'] for r in meta['runs']})>1]
    a.output.write_text(json.dumps(meta,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    statuses={row['status'] for r in meta['runs'] for row in r['results']}
    return 1 if 'FAIL' in statuses else 2 if 'INCONCLUSIVE' in statuses else 0
if __name__=='__main__':
    raise SystemExit(main())

