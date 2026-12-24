"""Promo videos and hero GIF from real app captures (screenshots/). No stock footage, no generated imagery.
python video.py  ->  video/promo-16x9.mp4, video/promo-9x16.mp4, gifs/hero.gif   (needs opencv, pillow, numpy, ffmpeg)"""
import pathlib,subprocess,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
R=pathlib.Path(__file__).resolve().parent.parent;FPS=30
F=lambda s:ImageFont.truetype(str(R/'source/manrope-800.ttf'),s)
shots=[cv2.imread(str(R/'screenshots'/n)) for n in ['01-gallery.png','02-inspector.png','03-list-sorted.png','04-light-folder.png','05-phone-width.png']]
def rounded(img,r=36):
    h,w=img.shape[:2];m=np.zeros((h,w),np.uint8)
    cv2.rectangle(m,(r,0),(w-r,h),255,-1);cv2.rectangle(m,(0,r),(w,h-r),255,-1)
    for c in [(r,r),(w-r,r),(r,h-r),(w-r,h-r)]:cv2.circle(m,c,r,255,-1,cv2.LINE_AA)
    return np.dstack([img,m])
CARDS=[rounded(s) for s in shots]
TALL=[rounded(cv2.imread(str(R/f'source/tall/0{i}.png'))) for i in range(1,6)]
# scene: shot, seconds, headline, caption, focus(x,y in shot 0..1) from->to, zoom from->to, yaw from->to
SCENES=[(0,3.6,'Every HTML file. One look.','Point it at a folder',(.5,.5),(.5,.45),.86,1.0,-24,-9),
        (1,3.4,'Open any page, big','Arrow keys flip through',(.5,.5),(.42,.45),1.0,1.14,12,4),
        (2,3.2,'Sort it your way','Name, date, size or folder',(.4,.35),(.45,.6),1.2,1.1,-10,-4),
        (3,3.2,'Jump between folders','Light or dark',(.4,.45),(.55,.45),1.1,1.0,10,3),
        (4,3.0,'Check phone widths','Desktop, tablet, phone',(.5,.55),(.5,.45),1.02,1.14,-9,-2)]
END=3.0
def ease(t):  # cubic-bezier-like in/out
    return t*t*(3-2*t)
def backdrop(W,H):
    y,x=np.mgrid[0:H//4,0:W//4].astype(np.float32);x/=W/4;y/=H/4
    img=np.zeros((H//4,W//4,3),np.float32)+(12,8,7)
    for cx,cy,col,r in [(.12,.08,(150,48,70),.62),(.95,.95,(88,95,10),.55),(.8,.1,(70,30,28),.45)]:
        d=np.sqrt((x-cx)**2+(y-cy)**2);img+=np.clip(1-d/r,0,1)[...,None]**2*col
    return cv2.resize(np.clip(img,0,255).astype(np.uint8),(W,H),interpolation=cv2.INTER_LINEAR)
def text_layer(W,H,head,cap,tall):
    im=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(im)
    hs=78 if tall else 64
    words=head.split();lines=['']
    for w in words:
        t=(lines[-1]+' '+w).strip()
        if d.textlength(t,font=F(hs))>W-140 and lines[-1]:lines.append(w)
        else:lines[-1]=t
    y=150 if tall else 48
    for l in lines:d.text((W/2,y),l,font=F(hs),fill=(246,247,251,255),anchor='ma');y+=int(hs*1.12)
    d.text((W/2,y+8),cap,font=F(38 if tall else 28),fill=(170,178,205,255),anchor='ma')
    return cv2.cvtColor(np.array(im),cv2.COLOR_RGBA2BGRA)
def blend(dst,src,a=1.0,dy=0):
    if dy:src=cv2.warpAffine(src,np.float32([[1,0,0],[0,1,dy]]),(src.shape[1],src.shape[0]))
    al=(src[...,3:].astype(np.uint16)*int(a*256))>>8
    dst[:]=((dst.astype(np.uint16)*(255-al)+src[...,:3].astype(np.uint16)*al)//255).astype(np.uint8)
def card(canvas,img,focus,zoom,yaw,cy,width):
    W,H=canvas.shape[1],canvas.shape[0];h,w=img.shape[:2]
    s=width/w*zoom;f=1900.0;a=np.radians(yaw);b=np.radians(3.0)
    fx,fy=(focus[0]-.5)*w*s*(zoom-.8),(focus[1]-.5)*h*s*(zoom-.8)
    pts=[]
    for px,py in [(0,0),(w,0),(w,h),(0,h)]:
        x,y=(px-w/2)*s,(py-h/2)*s
        x2,z=x*np.cos(a),x*np.sin(a);y2,z2=y*np.cos(b)-z*np.sin(b),y*np.sin(b)+z*np.cos(b)
        k=f/(f+z2);pts.append((W/2+x2*k-fx,cy+y2*k-fy))
    M=cv2.getPerspectiveTransform(np.float32([(0,0),(w,0),(w,h),(0,h)]),np.float32(pts))
    warp=cv2.warpPerspective(img,M,(W,H),flags=cv2.INTER_AREA if s<.5 else cv2.INTER_LINEAR)
    # soft shadow at quarter size
    sh=cv2.resize(warp[...,3],(W//4,H//4));sh=cv2.GaussianBlur(np.roll(sh,8,0),(0,0),12);sh=cv2.resize(sh,(W,H))
    canvas[:]=((canvas.astype(np.uint16)*(255-(sh[...,None].astype(np.uint16)*3>>2)))//255).astype(np.uint8)
    blend(canvas,warp)
def end_card(W,H,tall):
    im=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(im)
    icon=Image.open(R/'brand/icon-512.png').convert('RGBA').resize((190,190),Image.LANCZOS);im.alpha_composite(icon,((W-190)//2,H//2-250))
    fs=82 if tall else 96;parts=[('HTML Preview',(246,247,251)),('www',(167,139,255))]
    x=(W-sum(d.textlength(t,font=F(fs)) for t,_ in parts))/2
    for t,c in parts:d.text((x,H//2-20),t,font=F(fs),fill=c+(255,));x+=d.textlength(t,font=F(fs))
    d.text((W/2,H//2+130),'One file. Offline. Free and open source.',font=F(36),fill=(170,178,205,255),anchor='ma')
    return cv2.cvtColor(np.array(im),cv2.COLOR_RGBA2BGRA)
def render(W,H,out):
    tall=H>W;bg=backdrop(W,H);rng=np.random.default_rng(3)
    grain=[rng.integers(0,5,(H,W,1),np.uint8).repeat(3,2) for _ in range(6)]
    ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-movflags','+faststart',str(out)],stdin=subprocess.PIPE)
    n=0;prev=None;XF=12
    def emit(frame):
        nonlocal n
        ff.stdin.write(cv2.add(frame,grain[n%6]).tobytes());n+=1
    for i,sec,head,cap,f0,f1,z0,z1,y0,y1 in SCENES:
        total=int(sec*FPS);txt=text_layer(W,H,head,cap,tall);last=None
        for k in range(total):
            t=ease(k/(total-1));fr=bg.copy()
            if tall:
                card(fr,TALL[i],(.5,.5),.96+.06*t,(y0+(y1-y0)*t)*.45,H*.59,W*.9)
            else: card(fr,CARDS[i],(f0[0]+(f1[0]-f0[0])*t,f0[1]+(f1[1]-f0[1])*t),z0+(z1-z0)*t,y0+(y1-y0)*t,
                 H*(.57 if tall else .61),W*(1.55 if tall else .72))
            fade=min(1,k/10);blend(fr,txt,fade,(1-fade)*24);last=fr
            if prev is not None and k<XF:fr=cv2.addWeighted(prev,1-k/XF,fr,k/XF,0)
            emit(fr)
        prev=last
    ec=end_card(W,H,tall)
    for k in range(int(END*FPS)):
        fr=bg.copy();blend(fr,ec,min(1,k/18),(1-ease(min(1,k/24)))*30)
        if k<XF:fr=cv2.addWeighted(prev,1-k/XF,fr,k/XF,0)
        emit(fr)
    ff.stdin.close();assert ff.wait()==0
render(1920,1080,R/'video/promo-16x9.mp4');render(1080,1920,R/'video/promo-9x16.mp4')
subprocess.run(['ffmpeg','-y','-loglevel','error','-t','10','-i',str(R/'video/promo-16x9.mp4'),'-vf','fps=10,scale=800:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=96[p];[b][p]paletteuse=dither=bayer:bayer_scale=5','-loop','0',str(R/'gifs/hero.gif')],check=True)
