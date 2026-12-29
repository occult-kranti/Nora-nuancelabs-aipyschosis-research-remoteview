"""Build a standalone offline distribution with bundled calibration notes.

Usage: python lab/package_offline.py /path/to/output-folder
Only public, simulated data are used by the distribution.
"""
from pathlib import Path
import sys, json
here=Path(__file__).resolve().parent
out=Path(sys.argv[1])
out.mkdir(parents=True,exist_ok=True)
bench=json.loads((here/'benchmark.json').read_text())
b=bench['benchmark']
panels='<details><summary>Verified simulations · Reproduce the numbers</summary><p>Each of the 1,000 independent-guess runs used a different seed from 1 through 1,000. Both scripts are computer controls. Nobody called a persona.</p>'
panels+='<div class="scroll"><table style="margin-top:1rem"><thead><tr><th>Control</th><th>Observed</th><th>Expected</th></tr></thead><tbody>'
for name,k,ref in [('Independent guesses','null_rate',.2),('First slot every time','fixed_rate',.2),('Task code modulo five','id_mod_five_rate',.2),('A analytical, clues on 30%','leak_A_Analyze',.44)]:
    panels+=f'<tr><td>{name}</td><td>{b[k]:.2%}</td><td>{ref:.0%}</td></tr>'
panels+='</tbody></table></div><p>The default run uses one fixed seed, 20261229. Reproduce it with All 10 categories and Independent guesses. It has 84 simulated hits and 316 misses. Select View on any row to inspect the five candidates. Select All trials to download the complete CSV.</p></details>'
panels+='<details><summary>How to avoid showing examples in a study</summary><p>Before opening, rename an app copy Operator.html or Judge.html to start directly on that role. A third person should open Custody on an independent offline device. Keep the four creation files separate. The operator gets only the operator JSON. The judge gets a masked ballot after locking the replies. A study cannot be certified by the program alone.</p></details>'
s=(here.parent/'Blind-Image-Lab.html').read_text()
anchor='<details><summary>How do I collect actual answers?'
assert s.count(anchor)==1
s=s.replace(anchor,panels.replace("'","\\'")+anchor)
(out/'Blind-Image-Lab-Offline.html').write_text(s)
# Start on Record so an operator doesn't see example targets on opening.
voice=s.replace("location.hash==='#record'?", "(!location.hash||location.hash==='#record')?")
assert voice!=s
(out/'Blind-Image-Lab-Voice.html').write_text(voice)
