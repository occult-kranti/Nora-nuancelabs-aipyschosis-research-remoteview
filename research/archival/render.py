"""Make the three-page working paper with Pandoc, Playwright and locally installed Chromium."""
from pathlib import Path
import os, subprocess
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parent
src=(root/'manuscript.md').read_text()
before,rest=src.split('## Results\n')
results,discussion=rest.split('## Proposed blinded study\n')
pages=[before,'## Results\n'+results,'## Proposed blinded study\n'+discussion]
repo='https://github.com/occult-kranti/Nora-nuancelabs-aipyschosis-research-remoteview/blob/main/research/archival/'
docs=[]
for i,s in enumerate(pages,1):
    for f in ('episodes.csv','audit.md','audit.py'):
        s=s.replace(']('+f+')',']('+repo+f+')')
    if i==2:s=s.replace('## Results','## Results from the selected recordings')
    doc=subprocess.check_output(['pandoc','-f','gfm','-t','html5','--wrap','none'],input=s.encode()).decode()
    heading=['MATERIAL AND QUESTIONS','CONVERSATION ANALYSIS','STUDY DESIGN AND LIMITS'][i-1]
    docs.append(f'<section><header>EMMA + NORA &nbsp; / &nbsp; {heading}<b>{i} &nbsp; / &nbsp; 3</b></header><article>{doc}</article><footer>RESEARCH DRAFT &nbsp; / &nbsp; 29 DEC 2026<b>NO LIVE TRIAL RESULTS</b></footer></section>')
css="""
@page{size:letter;margin:0}*{box-sizing:border-box}body{margin:0;color:#162f32;font:11pt/1.39 "Liberation Serif",serif}
section{width:8.5in;height:11in;padding:.44in .63in;position:relative;break-before:page}
section:first-child{break-before:auto}header,footer{font:600 8pt/1.6 monospace;letter-spacing:.8pt;color:#25665f;border-bottom:1px solid #a1b8b3;padding-bottom:6pt;margin-bottom:13pt}
footer{border-top:1px solid #a1b8b3;border-bottom:0;position:absolute;bottom:.26in;left:.63in;right:.63in;padding-top:5pt}
b{float:right}h1{font:700 25pt/1.04 "Liberation Serif",serif;letter-spacing:-.6pt;margin:0 0 9pt}h2,h3{font:700 14pt/1.2 Arial,sans-serif;color:#174e4b;letter-spacing:-.3pt;margin:11pt 0 5pt}h3{font-size:12pt}p,ul,ol{margin:5pt 0 7pt}a{color:#0b645d;text-underline-offset:1.5pt}em{font:10pt Arial;color:#903922}th,td{text-align:left;vertical-align:top;border-bottom:1px solid #c6d5d0;padding:6pt}table{border-collapse:collapse;width:100%;font:10pt/1.3 Arial,sans-serif}th{background:#e9f0e9}td:nth-child(1){width:23%}td:nth-child(2){width:15%}li{margin-bottom:2pt}ol,ul{padding-left:17pt}section:last-child ul{font-size:10pt}
"""
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True,executable_path=os.environ.get('BROWSER_BIN') or None)
    p=browser.new_page()
    p.set_content('<title>Who named the event? • Emma and Nora</title><style>'+css+'</style>'+''.join(docs))
    print(p.evaluate("""() => Array.from(document.querySelectorAll('section'),s=>{
        const a=s.querySelector('article'), f=s.querySelector('footer');
        let size=14.666;
        while(a.getBoundingClientRect().bottom>f.getBoundingClientRect().top-14 && size>12){
            size-=.14; a.style.fontSize=size+'px';
        }
        const gap=f.getBoundingClientRect().top-a.getBoundingClientRect().bottom;
        if(gap<10)throw Error('Text exceeds page');
        return [size,gap]
    })"""))
    p.pdf(path=str(root/'Who-Named-the-Event.pdf'),prefer_css_page_size=True,print_background=True)
    browser.close()
