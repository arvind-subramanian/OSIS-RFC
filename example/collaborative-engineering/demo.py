"""Real local file observation and portable handoff. Scripted participants, no LLM or GPU.
Run from any cwd: python example/collaborative-engineering/demo.py
"""
from pathlib import Path
import sys, json, copy, tempfile, subprocess
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools'))
from osis_exchange import projection, freshness, reconcile_file, envelope, engine, load_snapshot

HERE=Path(__file__).resolve().parent
BASE=ROOT/'example/support-refunds/snapshots/3-after-quota-and-limit.yaml'

def write(path,data): path.write_text(json.dumps(data,indent=2,default=str)+'\n')

TOKEN_QUOTA='urn:ex:llm-gateway@3.1.0#support-tenant/token-quota'

def build_snapshots():
    """Baseline, the two independent candidate branches, and their combination."""
    baseline=load_snapshot(BASE)
    baseline.pop('findings_log',None)
    # Platform separately proposes 60,000 tokens per minute; the AI platform team separately proposes a model needing 90,000.
    # Build a clean baseline whose model needs 60,000 against the accepted 120,000; keep evidence out of this exercise.
    baseline['evidence']=[]; baseline['context']={}; baseline.pop('evaluation_scope',None)
    model=next(m for m in baseline['modules'] if m['id']=='urn:ex:model-y-runtime')
    model['interfaces'][0]['assumes'][0]['predicate'][0]['value']=60000
    model['revision']='0.9.0'
    def repin(snapshot,old,new):
        for b in snapshot['bindings']:
            for k in ('consumer','provider'): b[k]=b[k].replace(old+'#',new+'#')
        for a in snapshot['acceptance']:
            if a['module']==old: a['module']=new
    repin(baseline,'urn:ex:model-y-runtime@1.0.0','urn:ex:model-y-runtime@0.9.0')
    platform=copy.deepcopy(baseline)
    gateway=next(m for m in platform['modules'] if m['id']=='urn:ex:llm-gateway'); gateway['revision']='3.2.0'; gateway['interfaces'][0]['guarantees'][0]['predicate'][0]['value']=60000
    repin(platform,'urn:ex:llm-gateway@3.1.0','urn:ex:llm-gateway@3.2.0')
    ai=copy.deepcopy(baseline)
    newmodel=next(m for m in ai['modules'] if m['id']=='urn:ex:model-y-runtime'); newmodel['revision']='1.1.0'; newmodel['interfaces'][0]['assumes'][0]['predicate'][0]['value']=90000
    repin(ai,'urn:ex:model-y-runtime@0.9.0','urn:ex:model-y-runtime@1.1.0')
    combined=copy.deepcopy(ai); combined['modules']=[copy.deepcopy(gateway) if m['id']==gateway['id'] else m for m in combined['modules']]; repin(combined,'urn:ex:llm-gateway@3.1.0','urn:ex:llm-gateway@3.2.0')
    # Candidate branch snapshots use hypothetical mode, preserve baseline, and do not claim approval of new modules.
    for snap in (platform,ai,combined):
        snap['mode']='candidate'
        snap['acceptance']=[a for a in snap['acceptance'] if a['module'] not in ('urn:ex:llm-gateway@3.2.0','urn:ex:model-y-runtime@1.1.0')]
    return baseline,platform,ai,combined

def run():
    baseline,platform,ai,combined=build_snapshots()
    # candidate engine reports semantic compatibility separately from evidence/review routes
    for label,s in [('baseline',baseline),('platform branch',platform),('AI platform branch',ai),('combined',combined)]:
        r=engine.evaluate(s); expected='INCOMPATIBLE' if label=='combined' else 'COMPATIBLE'; assert r['system_aggregate']==expected,(label,r)
        print(f'{label}: {r["system_aggregate"]}')
    task={'id':'gateway-review','subjects':['urn:ex:llm-gateway'],'description':'Verify the gateway tenant quota','participant_kind':'human','viewpoint':'platform'}
    p=projection(baseline,task)
    with tempfile.TemporaryDirectory(prefix='osis-handoff-') as tmp:
        root=Path(tmp); config=root/'gateway-tenants.json'; write(config,{'support':{'tokens_per_minute':60000}})
        spec={'commitment':TOKEN_QUOTA,'file':'gateway-tenants.json','pointer':'/support/tokens_per_minute','property':'gateway.tokens_per_minute','unit':None,'recorded_by':['local-config-detector','platform-reviewer']}
        result=reconcile_file(baseline,root,spec); assert result['payload']['outcome']=='DIVERGENCE'
        print('actual configuration read: 60,000 vs accepted 120,000 tokens per minute; D1 finding generated')
        carried=copy.deepcopy(baseline); carried['findings_log']=result['payload']['findings']
        assert freshness(p,carried,task)['payload']['status']=='REASSESS'
        agent_task={'id':'next-session','subjects':['urn:ex:llm-gateway'],'participant_kind':'agent','description':'Investigate gateway quota drift'}
        handoff=projection(carried,agent_task); assert len(handoff['payload']['findings'])==1
        file=root/'projection.json'; write(file,handoff)
        subprocess.run(['node',str(HERE/'consumer.mjs'),str(file)],check=True)
        write(config,{'support':{'tokens_per_minute':120000}}); assert reconcile_file(baseline,root,spec)['payload']['outcome']=='MATCH'
        print('configuration corrected; previous finding remains historical until authorized disposition')
    print('PASS: concurrent contract assessment, generated finding, stale context, portable human-to-tool handoff')

if __name__=='__main__': run()
