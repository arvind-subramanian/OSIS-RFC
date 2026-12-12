"""Regression checks for previously identified identity, disclosure and scope defects."""
import copy, sys, unittest
from pathlib import Path
import yaml
import osis_check as e
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from osis_exchange import envelope, freshness, projection
F=Path(__file__).parent/'fixtures'
def fixture(name): return yaml.safe_load((F/(name+'.yaml')).read_text())['input']
class Integrity(unittest.TestCase):
    def test_ordered_values(self):
        a={'value':{'transitions':[['a','event','b']]}}; b=copy.deepcopy(a); b['value']['transitions'][0].reverse()
        self.assertNotEqual(e.digest(a),e.digest(b))
        self.assertEqual(e.digest({'modules':[{'id':'a'},{'id':'b'}]}),e.digest({'modules':[{'id':'b'},{'id':'a'}]}))
    def test_projection_withheld(self):
        s=fixture('P01'); g=s['modules'][1]['interfaces'][0]['guarantees'][0]; g['disclosed']=False
        p=e.project(s,yaml.safe_load((F/'P01.yaml').read_text())['task']); self.assertEqual(p['completeness'],'incomplete'); self.assertIsNone(next(d for d in p['depends_on'] if d['provider'].endswith('#reasoning/latency'))['guarantee']); self.assertTrue(p['coverage']['withheld'])
    def test_mapping_scope(self):
        s=fixture('G03'); s['context']['terrain_class']='urban'; r=e.evaluate(s); self.assertEqual(r['findings']['urn:ex:flood-platform@1.0.0#vertical-accuracy']['status'],'UNRESOLVED')
    def test_evaluator_identity(self):
        s=fixture('G01'); a=e.evaluate(s); b=e.evaluate(s,{})
        self.assertEqual(a['snapshot'],b['snapshot']); self.assertNotEqual(a['evaluation_identity'],b['evaluation_identity']); self.assertFalse(b['reproducible'])
    def test_aggregate_disclosure(self):
        s=fixture('L01'); s['modules'][1]['interfaces'][0]['guarantees'][0]['disclosed']=False
        self.assertNotEqual(e.evaluate(s)['findings']['urn:ex:cngfw-dp@4.0.0#tls-latency']['status'],'ESTABLISHED')
    def test_review_digest(self):
        s=fixture('W3'); c=copy.deepcopy(s['modules'][0]); c['revision']='3.1.0'; cs=s['changesets'][-1]; cs['candidate_module']=c; cs['reviewed_digest']=e.module_digest(c)
        self.assertEqual(e.evaluate(s)['governance']['changesets']['CS-19'],'reviewed_candidate'); c['interfaces'][0]['guarantees'][0]['predicate'][0]['value']=8
        self.assertEqual(e.evaluate(s)['governance']['changesets']['CS-19'],'rejected: reviewed_digest_mismatch')
    def test_reliance(self):
        r=e.evaluate(fixture('T12')); self.assertEqual(r['scoped_aggregate'],'COMPATIBLE'); self.assertEqual(r['engineering_status'],'OPEN'); self.assertTrue(r['reliance_assurance'])
    def test_provider_context(self):
        s=fixture('P01'); t={'id':'provider','subjects':['urn:ex:model-y-runtime']}; p=e.project(s,t)
        refs=[x['ref'] for x in p['declared_dependency_context']]; self.assertIn('urn:ex:model-y-runtime@1.0.0#reasoning/latency',refs); self.assertIn('urn:ex:support-agent@2.0.0#response-time',refs)
    def test_envelope_and_freshness(self):
        s=fixture('P01'); t=yaml.safe_load((F/'P01.yaml').read_text())['task']; p=projection(s,t); self.assertEqual(freshness(p,s,t)['payload']['status'],'CURRENT'); s['context']['model']='different'; self.assertEqual(freshness(p,s,t)['payload']['status'],'REASSESS')
if __name__=='__main__': unittest.main()
