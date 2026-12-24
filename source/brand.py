"""Regenerates brand/. Needs fonttools, playwright, pillow and manrope-800.ttf beside this file."""
import pathlib,json
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from playwright.sync_api import sync_playwright
from PIL import Image
HERE=pathlib.Path(__file__).parent;OUT=HERE.parent/'brand'
font=TTFont(HERE/'manrope-800.ttf');gs=font.getGlyphSet();cmap=font.getBestCmap()
def word(text,x,y,size,fills,track=-.03):
    k=size/font['head'].unitsPerEm;out=[];n=0
    for ch in text:
        g=cmap[ord(ch)];pen=SVGPathPen(gs);gs[g].draw(pen)
        fill=fills(ch,n);n+=ch=='w'
        out.append(f'<path fill="{fill}" transform="translate({x:.1f} {y}) scale({k:.5f} {-k:.5f})" d="{pen.getCommands()}"/>')
        x+=gs[g].width*k+track*size
    return ''.join(out),x
DEFS='<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#8b6dff"/><stop offset=".55" stop-color="#4b3fd1"/><stop offset="1" stop-color="#0d9c87"/></linearGradient></defs>'
def mark(bleed=False,safe=1.0):
    pages=('<rect x="9" y="11" width="34" height="27" rx="5" fill="#fff" opacity=".28"/>'
      '<rect x="15" y="18" width="34" height="27" rx="5" fill="#fff" opacity=".55"/>'
      '<rect x="21" y="25" width="34" height="28" rx="5" fill="#fff"/>'
      '<path d="M21 33h34" stroke="#d9d6f7" stroke-width="1.5"/>'
      '<circle cx="26" cy="29" r="1.6" fill="#ff8a5c"/><circle cx="31" cy="29" r="1.6" fill="#f5b301"/><circle cx="36" cy="29" r="1.6" fill="#0d9c87"/>'
      '<rect x="25" y="37" width="16" height="3.5" rx="1.75" fill="#4b3fd1"/><rect x="25" y="43" width="26" height="6" rx="2" fill="#35e0c2"/>')
    return DEFS+f'<rect width="64" height="64" rx="{0 if bleed else 15}" fill="url(#g)"/><g transform="translate({32*(1-safe)} {32*(1-safe)}) scale({safe})">{pages}</g>'
def svg(body,w,h): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">{body}</svg>'
(OUT/'mark.svg').write_text(svg(mark(),64,64));(OUT/'favicon.svg').write_text(svg(mark(),64,64))
for name,ink,ws in [('logo-on-light','#141622',['#6f4ef0','#3b5fd6','#067a68']),('logo-on-dark','#f3f4f8',['#a78bff','#6fa8ff','#35e0c2'])]:
    body,end=word('HTML Previewww',80,45,38,lambda c,n:ws[min(n,2)] if c=='w' else ink)
    (OUT/f'{name}.svg').write_text(svg(mark()+body,int(end)+6,64))
jobs=[('favicon-32.png','mark',32),('favicon-16.png','mark',16),('apple-touch-icon.png','bleed',180),('icon-192.png','mark',192),('icon-512.png','mark',512),('icon-1024.png','mark',1024),('icon-maskable-512.png','mask',512),('mark-512.png','mark',512)]
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page()
    def shot(src,w,h,out):
        g.set_viewport_size({'width':w,'height':h})
        g.set_content(f'<style>body{{margin:0}}svg{{display:block;width:{w}px;height:{h}px}}</style>{src}')
        g.screenshot(path=str(OUT/out),omit_background=True)
    for out,kind,s in jobs:
        shot(svg(mark(bleed=kind!='mark',safe=.8 if kind=='mask' else 1),64,64),s,s,out)
    for n in ['logo-on-light','logo-on-dark']:
        src=(OUT/f'{n}.svg').read_text();w=int(src.split('width="')[1].split('"')[0])
        shot(src,w*4,256,f'{n}.png')
    b.close()
Image.open(OUT/'icon-192.png').save(OUT/'favicon.ico',sizes=[(16,16),(32,32),(48,48)])
(OUT/'site.webmanifest').write_text(json.dumps({'name':'HTML Previewww','short_name':'Previewww','start_url':'../index.html','display':'standalone','background_color':'#07080c','theme_color':'#4b3fd1','icons':[{'src':'icon-192.png','sizes':'192x192','type':'image/png'},{'src':'icon-512.png','sizes':'512x512','type':'image/png'},{'src':'icon-maskable-512.png','sizes':'512x512','type':'image/png','purpose':'maskable'}]},indent=2))
