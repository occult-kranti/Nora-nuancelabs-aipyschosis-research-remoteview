"""Isolated end-to-end test. Artificial data only, never reads an external key or roster."""
import csv,json,unittest,subprocess,sys,tempfile,base64
from pathlib import Path
from unittest.mock import patch
import study as s
from custody.vault import unseal, canonical, validate_locks

class Study(unittest.TestCase):
    def test_flow(self):
        with tempfile.TemporaryDirectory() as d:
            base=Path(d)
            root=base/'demo'; key=base/'mock.key'; bank=root/'bank'
            def artificial(ids,b):
                # Unique inert JPEG-shaped byte strings. No real trials and no image decoding here.
                b.mkdir()
                with (b/'credits.csv').open('w') as f:
                    f.write('trial_id,slot,sha256_jpeg\n')
                    for i in ids:
                        (b/'photos'/i).mkdir(parents=True)
                        for a in s.SLOTS:
                            raw=b'\xff\xd8'+(i+a).encode()+b'\xff\xd9'
                            (b/'photos'/i/(a+'.jpg')).write_bytes(raw)
                            f.write(f'{i},{a},{s.digest(raw)}\n')
            with patch('scenes.generate',artificial),patch('study.subprocess.run'):
                s.setup(root,key,None)
            v=s.read(root/'study-vault.json'); plan=s.read(root/'plan.json')
            self.assertEqual(len(set(p['id'] for p in plan)),200)
            self.assertEqual(len([p for p in plan if p['mode']=='Analyze']),200)
            self.assertTrue(set(v['ids']).isdisjoint(s.read(s.HERE/'ids.json')))
            op=(root/'operator-private.html').read_text()
            for x in ('data:image/jpeg',plan[0]['alias'],'ciphertext','sha256_jpeg'):
                self.assertNotIn(x,op)
            rows=[dict(seq=p['seq'],status='response',response='Nora '+p['id']+' </script> imaginary',source='test/'+str(p['seq'])) for p in plan]
            rows[0].update(status='refusal',response='Declined')
            rows[1].update(status='silence',response='')
            for status in ('blocked','unrun','missing'):
                t=base/(status+'.json')
                s.write(t,dict(commitment=v['commitment'],rows=[dict(rows[0],status=status)]+rows[1:]))
                with self.assertRaises(ValueError):s.freeze(root,bank,t)
            with self.assertRaises(ValueError):s.validate(rows[:-1])
            with self.assertRaises(ValueError):s.validate([dict(rows[0],source=rows[1]['source'])]+rows[1:])
            with self.assertRaises(ValueError):s.validate([dict(rows[0],response='')]+rows[1:])
            t=base/'intake.json'; s.write(t,dict(commitment=v['commitment'],rows=rows))
            s.freeze(root,bank,t)
            with self.assertRaises(FileExistsError):s.freeze(root,bank,t)
            s.packet(root,bank)
            html=(root/'judge-private.html').read_text()
            self.assertNotIn('Nora '+plan[2]['id'],html)
            self.assertNotIn('</script> imaginary',html)
            self.assertNotIn('test/201',html)
            self.assertEqual(html.count('data:image/jpeg;base64,'),398*5)
            self.assertNotIn('ciphertext',html)
            f=base/'judging.json'
            j=dict(responses_sha256=s.hashfile(root/'responses.json'),
                   ranks={p['alias']:('12345' if p['seq']<=2 else '35241') for p in plan})
            s.write(f,j)
            # Only the mock custodian sees this synthetic key.
            a=base/'answers.json'
            subprocess.run([sys.executable,str(s.HERE/'custody/vault.py'),'reveal','--secret',str(key),
                '--vault',str(root/'study-vault.json'),'--plan',str(root/'plan.json'),
                '--responses',str(root/'responses.json'),'--judging',str(f),'--out',str(a)],check=True)
            bad=base/'bad.json'; s.write(bad,dict(j,responses_sha256='0'*64))
            with self.assertRaises(ValueError):s.score(root,bank,bad,a)
            alt=s.read(a); i=plan[0]['id']; alt[i]='A' if alt[i]!='A' else 'E'
            wrong=base/'wrong.json';s.write(wrong,alt)
            with self.assertRaises(ValueError):s.score(root,bank,f,wrong)
            s.score(root,bank,f,a)
            with (root/'all-trials.csv').open() as file: result=list(csv.DictReader(file))
            self.assertEqual(len(result),400)
            self.assertEqual(result[0]['outcome'],result[1]['outcome'],'Miss')
            self.assertEqual(result[1]['outcome'],'Miss')
            self.assertEqual(result[1]['rank'],'')
            correct=s.read(a)
            for row,p in zip(result[2:],plan[2:]):
                self.assertEqual(row['outcome'],'Hit' if p['display'][2]==correct[p['id']] else 'Miss')
            comp=s.read(root/'comparison.json')
            self.assertEqual(comp['hits'],sum(row['outcome']=='Hit' for row in result))
            self.assertAlmostEqual(comp['exploratory_shared_slot_null']['expected'],398/5)
            self.assertNotIn('</script> imaginary',(root/'results-private.html').read_text())
            with self.assertRaises(ValueError):s.score(root,bank,f,a)
            for file in ('operator-private.html','judge-private.html','results-private.html'):
                script=(root/file).read_text().split('<script>')[-1].split('</script>')[0]
                subprocess.run(['node','--check'],input=script.encode(),check=True)
    def test_mask(self):
        self.assertEqual(s.mask('Emma one two three four five six Nora','123456'),'[name] [code] [name]')
        self.assertEqual(s.safe_csv('=1'),"'=1")
        self.assertEqual(s.holm([.06,.01,.02]),[.06,.03,.04])
if __name__=='__main__':unittest.main()
