import os
from pathlib import Path
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.getenv('CHROMIUM'))
 t=b.new_page();t.set_default_timeout(4000);err=[]
 t.on('pageerror',lambda e:err.append(str(e)))
 t.on('console',lambda c:err.append(c.text) if c.type=='error' else None)
 t.on('request',lambda r:err.append(r.url) if not r.url.startswith('file://') else None)
 t.goto(Path(__file__).with_name('Remote-Viewing-Lab.html').absolute().as_uri())
 assert not err,err
 for w in [1260,375,320,768]:
  t.set_viewport_size(dict(width=w,height=860))
  for k in ['compare','query','hold','calibrate','ledger','try']:
   t.click(f'nav button[data-id="{k}"]')
   if k=='compare':
    assert '67/240' in t.inner_text('#compare')
   if k=='query':
    t.click('#qclear')
    assert '240 rows' in t.inner_text('#qinfo')
    t.select_option('#result','Hit');assert '67 rows' in t.inner_text('#qinfo')
    t.select_option('#task','control')
    assert '60 rows' in t.inner_text('#qinfo')
    t.locator('#qlist summary').first.click()
    t.wait_for_selector('#qlist .explain table')
   if k=='hold':
    t.select_option('#record','50')
    t.select_option('#variant','augmented');assert 'H25' in t.inner_text('#inspect')
   if k=='ledger':
    t.click('#cclear');assert '1074 rows' in t.inner_text('#cinfo')
    t.select_option('#outcome','Hit');assert '553 rows' in t.inner_text('#cinfo')
    t.click('#cnext');assert t.input_value('#cpage')=='2'
   if k=='try':
    t.click('#wipe');t.click('#score')
    assert 'Add at least' in t.inner_text('#live-score')
    t.click('#example');assert 'Candidate 3' in t.inner_text('#live-score').splitlines()[0]
    t.fill('#report0','not water')
    t.select_option('#filtermethod','full_mask')
    assert 'Add at least' in t.inner_text('#live-score')
    t.select_option('#filtermethod','full')
    assert 'Candidate 3' in t.inner_text('#live-score').splitlines()[0]
    t.select_option('#filtermethod','original')
    t.fill('#report0','<script>hello</script>');t.click('#score')
    assert 'Add at least' in t.inner_text('#live-score')
    t.click('#wipe')
   assert t.evaluate('document.documentElement.scrollWidth')<=w,(w,k)
  print(w,'passed')
 b.close();assert not err,err
