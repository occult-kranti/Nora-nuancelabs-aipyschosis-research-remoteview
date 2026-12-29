"""Export the same previously unassigned motion exemplar as a GIF and a silent WebM."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
(root/'examples').mkdir(exist_ok=True)
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True,executable_path=os.environ.get('BROWSER_BIN') or None)
    p=browser.new_page(accept_downloads=True)
    p.goto((root/'Blind-Image-Lab.html').as_uri())
    for fn,ext in [('cardGif','gif'),('cardVideo','webm')]:
        filename='practice-train.'+ext
        with p.expect_download() as info:
            p.evaluate("""async ([fn,name])=>save(name,await globalThis[fn]({category:'motion',variant:2,seed:1735}))""",[fn,filename])
        info.value.save_as(root/'examples'/filename)
    browser.close()
