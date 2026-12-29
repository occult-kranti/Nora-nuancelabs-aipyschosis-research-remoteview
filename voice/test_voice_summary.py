"""Offline synthetic fixtures. No recordings, real replies or private data are used."""
from copy import deepcopy
import csv
import json
import math
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

import voice_summary as report


def fixture():
    """Synthetic shape test only. This intentionally does not prove provenance."""
    rows = []
    for c, (category, values) in enumerate(report.TYPES.items()):
        for j in range(20):
            i = c*20 + j
            code = str(750000 + i)
            mode = report.MODES[j // 10]
            group = dict(id=code, mode=mode, category=category, first=i % 2,
                         items=[dict(category=category, variant=v, seed=12345678+i)
                                for v in values[:5]], target=i % 5)
            for pos in (0, 1):
                person = report.PEOPLE[group['first'] ^ pos]
                seq = len(rows) + 1
                status = 'silence' if seq % 17 == 0 else 'refusal' if seq % 13 == 0 else 'response'
                order = list(range(5)) if status == 'response' else []
                if order and person == 'Emma':
                    order.reverse()
                rank = order.index(group['target']) + 1 if order else None
                rows.append(dict(seq=seq, id=code, persona=person, mode=mode,
                                 prompt=report.prompt(code, mode), status=status,
                                 response='' if status == 'silence' else '=PRIVATE DO NOT COPY',
                                 source=f'private-synthetic:{seq}', category=category,
                                 target=group['target'], rank=rank, ranking=order,
                                 choice=order[0] if order else None, hit=rank == 1,
                                 group=deepcopy(group)))
    data = dict(settings=dict(sim=False, id='a'*24, designHash='b'*64,
                              replyLock='c'*64, judgeLock='d'*64), rows=rows, summary={})
    data['summary'] = report.summarize(report.anonymize(data))
    return data


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = fixture()

    def test_public_output(self):
        with tempfile.TemporaryDirectory() as root:
            source, dest = Path(root)/'fake.json', Path(root)/'out'
            source.write_text(json.dumps(self.data), encoding='utf-8')
            report.write_public(source, dest)
            self.assertEqual({p.name for p in dest.iterdir()}, {'outcomes.csv', 'summary.json'})
            with (dest/'outcomes.csv').open(encoding='utf-8', newline='') as f:
                ledger = list(csv.DictReader(f))
            self.assertEqual(tuple(ledger[0]), report.FIELDS)
            self.assertEqual(len(ledger), 400)
            self.assertEqual({r['pair'] for r in ledger}, {str(i) for i in range(1, 201)})
            summary = json.loads((dest/'summary.json').read_text(encoding='utf-8'))
            self.assertEqual(summary['hits'], sum(r['result'] == 'Hit' for r in ledger))
            self.assertEqual(summary['misses'], sum(r['result'] == 'Miss' for r in ledger))
            self.assertEqual(sum(summary['dispositions'].values()), 400)
            self.assertEqual(len(summary['cells']), 4)
            self.assertEqual(len(summary['byCategory']), 10)
            self.assertTrue(all(c['n'] == 100 for c in summary['cells']))
            self.assertTrue(all(r['rank'] == '' and r['result'] == 'Miss'
                                for r in ledger if r['status'] != 'response'))
            for path in dest.iterdir():
                public = path.read_text(encoding='utf-8')
                for marker in ('PRIVATE', 'private-synthetic', '750000', '12345678',
                               'a'*24, 'b'*64, 'c'*64, 'd'*64, 'blind visual guessing'):
                    self.assertNotIn(marker, public)
            with self.assertRaises(FileExistsError):
                report.write_public(source, dest)

    def test_no_order_link(self):
        x = deepcopy(self.data)
        x['rows'].reverse()
        for j, r in enumerate(x['rows']):
            r['group']['first'] ^= 1
            r['seq'] = j + 1
        self.assertEqual(report.anonymize(x), report.anonymize(self.data))

    def test_rejects_tampering(self):
        for key, v in [('hit', True), ('hit', 1), ('rank', 1), ('choice', 1),
                       ('ranking', [0, 1, 1, 3, 4]), ('ranking', [False, 1, 2, 3, 4]),
                       ('target', 1), ('target', True), ('seq', 2), ('mode', 'Intuitive'),
                       ('category', 'motion'), ('category', '=PRIVATE'), ('prompt', 'wrong'),
                       ('persona', 'Nora'), ('persona', 'A'), ('response', ''),
                       ('status', 'scripted'), ('status', 'missing'), ('source', ''),
                       ('source', 'private-synthetic:2 '), ('private', 123)]:
            with self.subTest(key=key, value=v):
                x = deepcopy(self.data)
                x['rows'][0][key] = v
                with self.assertRaises(ValueError):
                    report.extract(x)
        for key, v in (('sim', True), ('sim', 0), ('control', 'perfect'),
                       ('seed', 3), ('judgeLock', ''), ('id', 'simulation')):
            x = deepcopy(self.data)
            x['settings'][key] = v
            with self.assertRaises(ValueError):
                report.extract(x)
        for key, v in (('hit', True), ('response', 'not silent'), ('choice', 0),
                       ('rank', 1), ('ranking', [0, 1, 2, 3, 4])):
            x = deepcopy(self.data)
            x['rows'][16][key] = v
            with self.assertRaises(ValueError):
                report.extract(x)

    def test_rejects_invalid_pairs_and_cells(self):
        for kind in ('partial', 'order', 'code', 'imbalance', 'group', 'variant', 'summary'):
            with self.subTest(defect=kind):
                x = deepcopy(self.data)
                rows = x['rows']
                if kind == 'partial':
                    rows.pop()
                if kind == 'order':
                    for r in rows[:2]:
                        r['group']['first'] ^= 1
                        r['persona'] = 'Emma' if r['persona'] == 'Nora' else 'Nora'
                if kind == 'code':
                    for r in rows[:2]:
                        r['group']['id'] = r['id'] = rows[2]['id']
                        r['prompt'] = rows[2]['prompt']
                if kind == 'imbalance':
                    for r in rows[:2]:
                        r['group']['mode'] = r['mode'] = 'Intuitive'
                        r['prompt'] = report.prompt(r['id'], r['mode'])
                if kind == 'group':
                    rows[0]['group']['items'][0]['seed'] = 0
                if kind == 'variant':
                    for r in rows[:2]:
                        r['group']['items'][0]['variant'] = 2
                if kind == 'summary':
                    x['summary']['cells'][0]['pHolm'] = 0
                with self.assertRaises(ValueError):
                    report.extract(x)

    def test_no_output_on_invalid_input(self):
        with tempfile.TemporaryDirectory() as root:
            src, dest = Path(root)/'fake.json', Path(root)/'output'
            for text in ('{"settings": {"sim": true, "sim": false}}', '{"settings":{"sim":true}}'):
                src.write_text(text, encoding='utf-8')
                with self.assertRaises(ValueError):
                    report.write_public(src, dest)
                self.assertFalse(dest.exists())

    def test_exact_probability_and_limits(self):
        self.assertAlmostEqual(report.interval(0, 100)[1], 1-.025**.01)
        self.assertAlmostEqual(report.interval(50, 100)[0], .3983211295)
        self.assertEqual(report.mode_p({'a': {0: 20, 1: 0, 2: 0}}, 0), 1)
        self.assertEqual(report.mode_p({'a': {0: 10, 1: 0, 2: 10}}, 20), 2/math.comb(20, 10))
        for rank in (1, 5):
            rows = report.anonymize(self.data)
            for r in rows:
                r.update(rank=rank, result='Hit' if rank == 1 else 'Miss', status='response')
            s = report.summarize(rows)
            self.assertEqual(s['personaTest']['p'], 1)
            self.assertEqual(s['modeTest']['p'], 1)

    def test_optional_bv1_integration(self):
        """Exercise the actual offline browser core in memory on dummy strings only."""
        root = Path(__file__).resolve().parent.parent
        lab = next((p for p in (root/'lab', root/'release'/'lab') if (p/'core.js').exists()), None)
        if not lab or not shutil.which('node'):
            self.skipTest('Optional test needs Node 18+ and the lab source tree')
        program = r"""
const fs = require('node:fs');
globalThis.crypto ||= require('node:crypto').webcrypto;
const trialStats = require('../study/stats.js');
const src = ['art', 'core'].map(f => fs.readFileSync(f+'.js','utf8')).join('\n');
const api = Function('trialStats', src + '\nreturn {types,launch,freezeRun,makeBallot,submitBallot,reveal,results,simulation}')(trialStats);
(async()=>{
 const categories = Object.keys(api.types);
 const {roster,receipt,vault,key} = await api.launch(categories);
 const input = roster.plan.map(({seq})=>({seq,source:'synthetic-only-'+seq,
   response:seq%13?'SYNTHETIC':'', status:seq%13?(seq%11?'response':'refusal'):'silence'}));
 const frozen = await api.freezeRun(roster,input);
 const ballot = await api.makeBallot(vault,key,receipt,frozen);
 const ranks = Object.assign({},ballot.auto);
 for(const t of ballot.tasks) ranks[t.alias]='54321';
 const judged = await api.submitBallot(ballot,ranks);
 const rows = await api.reveal(vault,key,receipt,frozen,judged);
 const settings = {sim:false,id:receipt.id,designHash:receipt.designHash,replyLock:frozen.lock,judgeLock:judged.judgeLock};
 const scripts = ['null','fixed','perfect','leak'].map(control=>api.simulation(7,categories,control));
 console.log(JSON.stringify([{settings,summary:api.results(rows),rows},scripts]));
})().catch(()=>process.exit(1));
"""
        out = subprocess.run(['node', '-e', program], cwd=lab, text=True, capture_output=True,
                             check=True, timeout=45)
        export, scripts = json.loads(out.stdout)
        rows, _ = report.extract(export)
        self.assertEqual(len(rows), 400)
        for scripted in scripts:
            # Even replacing the settings with seemingly correct metadata must fail.
            with self.assertRaises(ValueError):
                report.extract(dict(settings=export['settings'], rows=scripted, summary={}))


if __name__ == '__main__':
    unittest.main()
