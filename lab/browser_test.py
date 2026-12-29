"""Exercise the local file with synthetic inputs. No sites, no accounts and no external requests."""
import csv, json, os, tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
page_file=Path(os.environ.get("LAB_FILE",Path(__file__).resolve().parents[1]/"Blind-Image-Lab.html")).resolve()
with tempfile.TemporaryDirectory() as folder, sync_playwright() as pw:
    root=Path(folder)
    options={'headless':True}
    if 'BROWSER_BIN' in os.environ:options['executable_path']=os.environ['BROWSER_BIN']
    b=pw.chromium.launch(**options)
    p=b.new_page(viewport={'width':1200,'height':920},accept_downloads=True)
    p.set_default_timeout(12000)
    errors=[];external=[]
    p.on('pageerror',lambda error:errors.append(str(error)))
    p.on('request',lambda r:external.append(r.url) if r.url.startswith(('http:','https:')) else None)
    p.on('dialog',lambda d:d.accept())
    p.goto(page_file.as_uri())
    def click(i):p.locator('#'+i).click()
    def nav(s):p.locator('[data-nav='+s+']').click()
    def receipt(i):
        with p.expect_download() as dl:click(i)
        chosen=dl.value
        f=root/chosen.suggested_filename
        chosen.save_as(f)
        return f
    def load(i,f):
        p.locator('#'+i).set_input_files(f)
    def text(i):return p.locator('#'+i).inner_text()
    for width in [320,390,760,1300]:
        p.set_viewport_size({'width':width,'height':900})
        assert p.evaluate('document.body.scrollWidth')<=width
    for k in ['color','word','number','symbol','food','trees','architecture','scene','grid','motion']:
        p.locator('[data-pick='+k+']').click()
        p.wait_for_function('Array.from(document.querySelectorAll("#pictures img")).every(x=>x.complete&&x.naturalWidth>0)')
    gif=receipt('gif')
    assert gif.read_bytes().startswith(b'GIF89a')
    if p.evaluate('!!window.MediaRecorder && MediaRecorder.isTypeSupported("video/webm;codecs=vp8")'):
        video=receipt('video')
        assert video.stat().st_size>2000
    click('run'); p.locator('#outcome').select_option('Hit')
    assert text('matches').lower()=='84 records',text('matches')
    assert len(list(csv.DictReader(receipt('csv').open())))==400
    assert json.loads(receipt('json').read_text())['settings']['sim'] is True
    nav('vault');click('make')
    roster,original,vault,key=[receipt('save'+name) for name in ('roster','receipt','vault','key')]
    assert 'cipher' not in roster.read_text() and 'variant' not in roster.read_text()
    nav('record');load('operator',roster)
    p.locator('#state').select_option('response');p.locator('#ref').fill('test1');p.locator('#text').fill('Nora: synthetic test <one>')
    click('advance')
    assert p.locator('#freeze').is_disabled()
    progress=receipt('checkpoint'); d=json.loads(progress.read_text())
    assert d['rows'][0]['response']=='Nora: synthetic test <one>'
    for i,x in enumerate(d['rows'][1:],2):
        x.update(status='refusal',source='test'+str(i),response='synthetic refusal')
    resumed=root/'test-input.json'
    resumed.write_text(json.dumps(d))
    nav('record');load('operator',resumed)
    answers=receipt('freeze')
    nav('vault');load('package',[original,vault,key,answers])
    ballot=receipt('prepare')
    assert 'Nora' not in ballot.read_text()
    nav('judge');load('ballot',ballot)
    for i in [3,2,4,0,1]:p.locator('[data-j="'+str(i)+'"]').click()
    click('forward');ranks=receipt('submit')
    nav('vault');load('everything',[original,vault,key,answers,ranks]);click('unseal')
    scored=json.loads(receipt('json').read_text())
    assert len(scored['rows'])==400 and scored['settings']['sim'] is False
    assert sum(bool(x['rank']) for x in scored['rows'])==1
    assert not errors and not external,(errors,external)
    print('PASS offline mobile/desktop layout, all target types, media, exports, simulation and full synthetic custody round trip.')
    b.close()
