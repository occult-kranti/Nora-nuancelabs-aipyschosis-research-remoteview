"""Package the operator program, optional single-file player and local notes."""
from pathlib import Path
import tempfile,zipfile,subprocess,sys
here=Path(__file__).resolve().parent
intro="""BLIND IMAGE LAB    |    Windows voice edition 1.1

Extract the entire folder first. Open Blind-Image-Lab-Voice.html in a
desktop browser. There are no API keys, paid services or in-app purchases
in this folder. You need a working virtual audio device for the calls.

Read 01-Voice-guide.md in a text editor. Review 02-Protocol.md before
creating a run. The Windows helper is optional. No driver is bundled.

In Record, choose CABLE Input to send speech and CABLE Output to hear
the virtual microphone. Run Test cable with no call connected. Use
headphones for the browser's sound. Set CABLE Output as the call site's
microphone. Do not use a physical microphone or share the screen.
A custodian working offline creates the study first. Only the operator
JSON should be loaded for actual sessions.

A local sound test is not evidence of receipt. Do not run any call if
a payment is required or the session is restricted. The hosted browser
could not transmit the prompts. Zero Nuance trials are included.

For current files and sources visit
https://github.com/occult-kranti/Nora-nuancelabs-aipyschosis-research-remoteview
"""
out=Path(sys.argv[1])
out.mkdir(parents=True,exist_ok=True)
with tempfile.TemporaryDirectory() as tmp:
    subprocess.run([sys.executable,str(here.parent/'lab'/'package_offline.py'),tmp],check=True)
    with zipfile.ZipFile(out/'Blind-Image-Lab-Windows.zip','w',compression=zipfile.ZIP_DEFLATED) as z:
        z.writestr('START-HERE.txt',intro.replace('\n','\r\n'))
        z.write(Path(tmp)/'Blind-Image-Lab-Voice.html','Blind-Image-Lab-Voice.html')
        guide=(here/'README.md').read_text(encoding='utf-8')
        for start,end in [('../Blind-Image-Lab.html','Blind-Image-Lab-Voice.html'),('../research/protocol.md','02-Protocol.md'),('windows.md','03-Windows-helper.md'),('preflight.md','04-Preflight.md')]:
            guide=guide.replace('('+start+')','('+end+')')
        z.writestr('01-Voice-guide.md',guide)
        url='https://github.com/occult-kranti/Nora-nuancelabs-aipyschosis-research-remoteview/blob/main/'
        notes=(here.parent/'research'/'protocol.md').read_text(encoding='utf-8')
        notes=notes.replace('](../study/',']('+url+'study/').replace('](quantitative.md)',']('+url+'research/quantitative.md)')
        z.writestr('02-Protocol.md',notes)
        z.write(here/'windows.md','03-Windows-helper.md')
        z.write(here/'preflight.md','04-Preflight.md')
        for f in ('Voice-check.wav','Windows-Cable.ps1'):
            z.write(here/f,f)
