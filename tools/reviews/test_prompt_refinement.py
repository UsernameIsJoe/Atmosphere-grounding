#!/usr/bin/env python3
"""Runner boundaries using cached actual responses, never model-quality gold."""
import argparse,contextlib,copy,io,json,tempfile,time,unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import review_prompt_refinement as module

class Tests(unittest.TestCase):
    def args(self,out):return SimpleNamespace(requests=REQUESTS,partitions=PARTITIONS,output=Path(out),deadline=time.time()+7200)
    def test_examples_excluded_and_thinking_is_paired(self):
        with tempfile.TemporaryDirectory() as out:
            cfg,rows=module.freeze(self.args(out));a,b,c=cfg['arms'];self.assertEqual([len(x['ids']) for x in cfg['arms']],[32,29,8]);self.assertFalse(set(b['ids'])&set(cfg['excluded_example_ids']));self.assertLessEqual(set(c['ids']),set(b['ids']));self.assertEqual(b['prompt'],c['prompt']);self.assertFalse(b['think']);self.assertTrue(c['think'])
    def test_cached_response_replay_completes_all_arms(self):
        calls=[]
        def api(path,data=None,timeout=180):
            if path=='tags':return dict(models=[dict(name=module.MODEL,digest=module.DIGEST)])
            if path in ['version','show','generate']:return {}
            self.assertEqual(path,'chat');rid=BY_TEXT[json.loads(data['messages'][1]['content'])['review_text']];calls.append((rid,data['think']));return copy.deepcopy(RESPONSES[rid])
        with tempfile.TemporaryDirectory() as out,patch.object(module,'api',side_effect=api),patch.object(module.subprocess,'run'),contextlib.redirect_stdout(io.StringIO()):
            module.run(self.args(out));self.assertEqual(len(calls),69);self.assertEqual(sum(t for _,t in calls),8);self.assertEqual(json.loads((Path(out)/'COMPLETE.json').read_text())['calls'],69)
            for p in Path(out).glob('*/results/*/candidate_inputs.json'):
                c=json.loads(p.read_text());self.assertIn(c['source_review_text'],BY_TEXT);self.assertFalse(c['training_admitted']);self.assertEqual(c['descriptor_mapping_state'],'not_run')
    def test_transport_failure_stops_without_retry_and_preserves_source(self):
        chats=[]
        def api(path,data=None,timeout=180):
            if path=='tags':return dict(models=[dict(name=module.MODEL,digest=module.DIGEST)])
            if path in ['version','show']:return {}
            chats.append(path);raise TimeoutError('timed out')
        with tempfile.TemporaryDirectory() as out,patch.object(module,'api',side_effect=api),patch.object(module.subprocess,'run'),contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaisesRegex(RuntimeError,'Transport failed'):module.run(self.args(out))
            self.assertEqual(chats,['chat']);root=Path(out);self.assertFalse((root/'COMPLETE.json').exists());raw=list((root/'commercial/raw.jsonl').read_text().splitlines());self.assertEqual(len(raw),1);c=json.loads(next(root.glob('commercial/results/*/candidate_inputs.json')).read_text());self.assertIn(c['source_review_text'],BY_TEXT);self.assertFalse(c['original_available'])
    def test_started_run_cannot_be_repeated(self):
        with tempfile.TemporaryDirectory() as out,patch.object(module,'api') as api:
            (Path(out)/'STARTED.json').write_text('{}')
            with self.assertRaisesRegex(AssertionError,'Refusing repeated inference'):module.run(self.args(out))
            api.assert_not_called()

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--requests',type=Path,required=True);p.add_argument('--partitions',type=Path,required=True);p.add_argument('--baseline',type=Path,required=True);a,rest=p.parse_known_args();REQUESTS=a.requests;PARTITIONS=a.partitions;rows=list(map(json.loads,REQUESTS.read_text().splitlines()));BY_TEXT={r['review_text']:r['review_id'] for r in rows};RESPONSES={r['review_id']:r['ollama_response'] for r in map(json.loads,(a.baseline/'raw.jsonl').read_text().splitlines())};unittest.main(argv=['tests']+rest)
