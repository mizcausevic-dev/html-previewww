"""Renders social/ from the screenshots and logo. Edit the copy or layout here."""
import pathlib,base64
from playwright.sync_api import sync_playwright
R=pathlib.Path(__file__).resolve().parent.parent
u=lambda p,m='image/png':f'data:{m};base64,'+base64.b64encode((R/p).read_bytes()).decode()
font=base64.b64encode((R/'source/manrope-800.ttf').read_bytes()).decode()
shot=u('screenshots/01-gallery.png');shot2=u('screenshots/02-inspector.png');mark=u('brand/mark.svg','image/svg+xml')
# name: width, height, layout, headline, subline
JOBS={'og-1200x630':(1200,630,'split','See every HTML file at once','Free, offline folder previews in your browser'),
'github-social-preview-1280x640':(1280,640,'split','See every HTML file at once','One file. No install. MIT licensed.'),
'post-square-1080x1080':(1080,1080,'stack','Stop opening HTML files one by one','Point it at a folder. See all of them.'),
'post-portrait-1080x1350':(1080,1350,'stack','Stop opening HTML files one by one','Point it at a folder. See all of them.'),
'story-1080x1920':(1080,1920,'stack','Your HTML folder, finally visible','Offline. No install. One file.'),
'cover-linkedin-1584x396':(1584,396,'cover','See every HTML file at once','Free and offline'),
'cover-x-1500x500':(1500,500,'cover','See every HTML file at once','Free and offline'),
'cover-youtube-2560x1440':(2560,1440,'center','See every HTML file at once','Free and offline')}
def html(w,h,kind,head,sub):
    s=min(w,h*1.9)/1200 if kind!='stack' else w/1080
    brand=f'<div style="display:flex;align-items:center;gap:{14*s}px;font-size:{30*s}px"><img src="{mark}" width="{48*s}">HTML Preview<span style="color:#a78bff;margin-left:{-14*s}px">www</span></div>'
    img=lambda src,st:f'<img src="{src}" style="position:absolute;border-radius:{16*s}px;border:1px solid #ffffff30;box-shadow:0 {40*s}px {90*s}px -{20*s}px #000;{st}">'
    title=lambda fs,mw:f'<div style="font-size:{fs}px;letter-spacing:-.04em;line-height:1.04;max-width:{mw}px;margin:{22*s}px 0 {14*s}px">{head}</div><div style="font-size:{fs*.36}px;color:#aab0c8">{sub}</div>'
    if kind=='split':
        body=f'<div style="position:absolute;left:64px;top:{h*.2}px">{brand}{title(58,440)}</div>'+img(shot,f'left:{w*.47}px;top:{h*.17}px;width:{w*.68}px;transform:perspective(1800px) rotateY(-14deg) rotateX(3deg)')
    elif kind=='stack':
        top={1080:470,1350:520,1920:720}[h]
        body=f'<div style="position:absolute;left:72px;right:72px;top:{150 if h>1500 else 70}px">{brand}{title(80 if h>1200 else 70,900)}</div>'+img(shot,f'left:60px;top:{top}px;width:1180px;transform:perspective(2200px) rotateY(-12deg) rotateX(8deg)')+(img(shot2,f'left:200px;top:{top+520}px;width:1000px;transform:perspective(2200px) rotateY(-12deg) rotateX(8deg)') if h>1200 else '')
    elif kind=='cover':
        body=f'<div style="position:absolute;left:{w*.2 if w==1584 else 90}px;top:{h*.2}px">{brand}{title(h*.11,w*.4)}</div>'+img(shot,f'left:{w*.64}px;top:{h*.12}px;width:{w*.44}px;transform:perspective(1600px) rotateY(-16deg) rotateX(5deg)')
    else:  # YouTube: keep text inside the central 1546x423 safe area
        body=img(shot,'left:180px;top:-520px;width:1400px;opacity:.28;transform:rotate(-6deg)')+img(shot2,'left:1150px;top:1020px;width:1300px;opacity:.28;transform:rotate(-6deg)')+f'<div style="position:absolute;left:507px;width:1546px;top:540px;text-align:center"><div style="display:flex;justify-content:center">{brand}</div>{title(92,1546)}</div>'
    return f'<style>@font-face{{font-family:M;src:url(data:font/ttf;base64,{font})}}body{{margin:0;width:{w}px;height:{h}px;overflow:hidden;position:relative;color:#f3f4f8;font-family:M;background:radial-gradient(60% 70% at 15% 10%,#3a2b8f,transparent 70%),radial-gradient(50% 60% at 95% 95%,#0b5d55,transparent 70%),#07080c}}</style>{body}'
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page()
    for n,j in JOBS.items():
        g.set_viewport_size({'width':j[0],'height':j[1]});g.set_content(html(*j));g.wait_for_timeout(200);g.screenshot(path=str(R/'social'/f'{n}.png'))
    b.close()
