"""Builds docs/one-pager (HTML + PDF) and docs/demo-deck (PPTX + PDF)."""
import pathlib,base64,subprocess
from playwright.sync_api import sync_playwright
from pptx import Presentation
from pptx.util import Inches as I,Pt
from pptx.dml.color import RGBColor as C
from PIL import Image
R=pathlib.Path(__file__).resolve().parent.parent;D=R/'docs'
u=lambda p,m='image/png':f'data:{m};base64,'+base64.b64encode((R/p).read_bytes()).decode()
font=lambda w:base64.b64encode((R/f'source/manrope-{w}.ttf').read_bytes()).decode()
page=f'''<!doctype html><meta charset="utf-8"><title>HTML Previewww one-pager</title><style>
@font-face{{font-family:M;src:url(data:font/ttf;base64,{font(500)})}}@font-face{{font-family:M;font-weight:800;src:url(data:font/ttf;base64,{font(800)})}}
@page{{size:Letter;margin:0}}body{{margin:0;width:8.5in;height:11in;padding:.6in;box-sizing:border-box;font:11.5pt/1.5 M,sans-serif;color:#141622}}
h1{{font-size:28pt;letter-spacing:-.03em;line-height:1.1;margin:.3in 0 .1in}}h2{{font-size:12pt;margin:.2in 0 .05in;color:#5b45e0}}img{{max-width:100%}}
.g{{display:grid;grid-template-columns:1fr 1fr;gap:0 .3in}}ul{{margin:0;padding-left:18px}}</style>
<img src="{u('brand/logo-on-light.svg','image/svg+xml')}" style="width:3.2in">
<h1>See every HTML file in a folder at once</h1><p>A free, single-file gallery that runs in your browser. No install, no account, works offline.</p>
<img src="{u('screenshots/01-gallery.png')}" style="border:1px solid #ddd;border-radius:10px">
<div class="g"><div><h2>Problem</h2><p>HTML files all share one icon, so finding the right report or mockup means opening them one by one.</p></div>
<div><h2>What you get</h2><ul><li>Thumbnails, grid or list</li><li>Sort, filter, folders, stars</li><li>Large preview at phone and tablet widths</li></ul></div>
<div><h2>Safety</h2><p>Sandboxed previews, scripts off by default, web resources blocked.</p></div>
<div><h2>Good to know</h2><p>Tested in headless Chromium. Downloads, Documents and Desktop open through "Open any folder". MIT licence, by Kinetic Gain LLC.</p></div></div>'''
(D/'one-pager.html').write_text(page,encoding='utf-8')
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page();g.set_content(page);g.wait_for_timeout(500);g.pdf(path=str(D/'one-pager.pdf'),format='Letter',print_background=True);b.close()
P=Presentation();P.slide_width,P.slide_height=I(13.333),I(7.5)
BG,INK,MUTE,ACC=C(7,8,12),C(243,244,248),C(170,176,200),C(167,139,255)
def slide(title,lines=(),img=None,notes=''):
    s=P.slides.add_slide(P.slide_layouts[5]);s.background.fill.solid();s.background.fill.fore_color.rgb=BG
    t=s.shapes.title;t.left,t.top,t.width,t.height=I(.6),I(.4),I(12),I(1);t.text=title
    r=t.text_frame.paragraphs[0];r.alignment=1;r.font.size=Pt(38);r.font.bold=True;r.font.name='Manrope';r.font.color.rgb=INK
    if lines:
        tb=s.shapes.add_textbox(I(.6),I(1.8),I(3.8 if img else 11),I(4.8)).text_frame;tb.word_wrap=True
        for i,l in enumerate(lines):
            q=tb.paragraphs[0] if i==0 else tb.add_paragraph();q.text=l;q.font.size=Pt(20);q.font.name='Manrope';q.font.color.rgb=MUTE;q.space_after=Pt(16)
    if img:
        im=Image.open(R/img);w,h=im.size;W=8.1 if lines else 9.2;H=W*h/w
        if H>5.6:H=5.6;W=H*w/h
        s.shapes.add_picture(str(R/img),I(12.73-W if lines else (13.333-W)/2),I(1.6),I(W),I(H))
    s.notes_slide.notes_text_frame.text=notes
slide('HTML Previewww',['See every HTML file in a folder at once.','One file. No install. Works offline.'],'screenshots/01-gallery.png','Open with the gallery already loaded.')
slide('The problem',['Every HTML file gets the same browser icon.','File names rarely say what is inside.','Finding one means opening them one by one.'],notes='Show a real folder in Explorer.')
slide('Open a folder',['Thumbnails for every page, up to 6 folders deep.','Downloads, Documents, Desktop: use Open any folder.'],'screenshots/01-gallery.png','Demo: Open folder, pick the Studio demo.')
slide('Look closer',['Large preview','Desktop, tablet and phone widths','Arrow keys for next and previous'],'screenshots/02-inspector.png','Demo: click Revenue pulse, then use the arrows.')
slide('Sort and filter',['Date, name, size or folder','Search names, titles and page text','Grid or list'],'screenshots/03-list-sorted.png','Demo: switch to List, sort by name, press /.')
slide('Folders and themes',['Collapsible folder tree with counts','One-click filters','Light and dark'],'screenshots/04-light-folder.png','Demo: click marketing, then toggle the theme.')
slide('Built to be careful',['Sandboxed previews without same-origin access','Page scripts off until you turn them on','Web resources blocked by policy','Not a malware scanner: only enable scripts for folders you trust'],notes='Be plain about what it does not do.')
slide('Get it',['Download index.html and open it in Chrome or Edge.','Free, MIT licensed, by Kinetic Gain LLC.','Tell us what breaks on your biggest folder.'],'screenshots/05-phone-width.png','github.com/mizcausevic-dev/html-previewww')
P.core_properties.author=P.core_properties.last_modified_by='Kinetic Gain LLC';P.core_properties.title='HTML Previewww';P.core_properties.comments=''
P.save(D/'demo-deck.pptx')
subprocess.run(['soffice','--headless','--convert-to','pdf','--outdir',str(D),str(D/'demo-deck.pptx')],check=True,capture_output=True)
