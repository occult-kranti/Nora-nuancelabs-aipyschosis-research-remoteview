from pathlib import Path
p=Path(__file__).resolve().parent
modules=['../study/stats.js','art.js','gif.js','core.js','../voice/bank.js','../voice/speech.js','ui.js']
src='\n;\n'.join((p/f).read_text() for f in modules)
assert '</script' not in src.lower()
(p.parent/'Blind-Image-Lab.html').write_text((p/'page.html').read_text().replace('/*BUNDLE*/',src))
