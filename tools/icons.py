"""Draws the app icons from the unicorn in index.html. Needs playwright: python3 tools/icons.py"""
import os
from playwright.sync_api import sync_playwright
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with sync_playwright() as p:
    b=p.chromium.launch(channel='chromium');pg=b.new_page(viewport={'width':512,'height':512});pg.goto('file://'+R+'/index.html')
    svg=pg.evaluate("document.querySelector('.uni .head').outerHTML");sty="--m1:#ff6fa8;--m2:#ffc93c;--m3:#38b9c9;--pink:#d92670"
    for name,size,k in(('180',180,1.0),('192',192,1.0),('512',512,1.0),('mask',512,.78)):
        rays=''.join(f'<circle cx="256" cy="330" r="{r}" fill="none" stroke="{c}" stroke-width="26"/>' for r,c in zip(range(318,180,-26),['#e8324f','#ff8a2b','#ffc93c','#4cb86a','#38b9c9','#b04bc0']))
        pg.set_viewport_size({'width':size,'height':size})
        pg.set_content(f'<style>*{{margin:0}}svg{{display:block;{sty}}}</style><svg width="{size}" height="{size}" viewBox="0 0 512 512"><rect width="512" height="512" fill="#9fdfe6"/>{rays}<circle cx="256" cy="330" r="175" fill="#d9f4f4"/><g transform="translate(256 262) scale({2.05*k}) translate(-116 -110)">{svg}</g></svg>')
        pg.screenshot(path=f'{R}/icons/{name}.png')
    b.close()
