"""Shared drawing code for the colorful look (Pillow only, no browser).

Fonts are in tools/assets/fonts. Pictures are Google's 3D Noto Emoji, downloaded
once from github.com/googlefonts/noto-emoji into tools/assets/emoji.
"""
import json, math, random, re, urllib.request
from pathlib import Path
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
ASSETS=Path(__file__).resolve().parent.parent/'assets'
F=str(ASSETS/'fonts')+'/'
NAMES=json.loads((ASSETS/'emoji.json').read_text())
EMOJI_URL='https://raw.githubusercontent.com/googlefonts/noto-emoji/main/3D/png/512/emoji_u%s.png'
HL='#FFE14D'  # highlight and button yellow
# One pattern + four colors per post. Use a different one for each post of a week.
STYLES={
 'blobs':['#FF5D73','#FFC233','#7350FF','#21C7B0'],
 'rays':['#FFD02E','#7350FF','#FF7A3D','#1FC4B2','#2456FF','#FF5D8F'],
 'dots':['#2456FF','#FF5A4F','#FFC52E','#19C2DE'],
 'stripes':['#7350FF','#FF8A3D','#FF5D8F','#19B9F2','#FFC52E','#21C48D'],
 'waves':['#17B8F5','#FF9A3D','#14C38E','#FF6FA3'],
 'confetti':['#FF4F8B','#19C2B0','#FFB627','#7350FF','#2F8CFF','#FF7A3D'],
 'check':['#35B84B','#FF7A3D','#FFC933','#F2545B'],
}
def theme(post,index):
    st=post.get('style') or list(STYLES)[index%len(STYLES)]
    return st,post.get('colors') or STYLES[st]
EMO=re.compile('[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F\u20E3]+ ?')  # the text fonts have no emoji
def fix(s):
    s=EMO.sub('',s).strip()
    return re.sub(r"(^|[\s(])'",r'\1‘',s).replace("'",'’')
def marked(s):
    """*words* (or the older <em>words</em>) get the highlight box; with neither, the last words do."""
    s=fix(re.sub('</?em>','*',s))
    if '*' in s: return s
    w=s.split(' '); k=2 if len(w)>5 else 1
    return s if len(w)<3 else ' '.join(w[:-k])+' *'+' '.join(w[-k:])+'*'
def emoji_file(n):
    code=NAMES.get(n,n); p=ASSETS/'emoji'/f'{code}.png'
    if not p.exists():
        if not re.fullmatch('[0-9a-f_]{2,40}',code): raise SystemExit(f'Unknown emoji {n!r}: use a name from assets/emoji.json or a code such as 1f355')
        p.parent.mkdir(parents=True,exist_ok=True); p.write_bytes(urllib.request.urlopen(EMOJI_URL%code,timeout=60).read())
    return p
INK='#15122E'; WHITE='#FFFFFF'
@lru_cache(None)
def font(name,size,wght=700):
    if name=='pop': return ImageFont.truetype(F+'Poppins-ExtraBold.ttf',size)
    f=ImageFont.truetype(F+('DMSans.ttf' if name=='dm' else 'NotoDeva.ttf'),size)
    f.set_variation_by_axes([min(40,size),wght] if name=='dm' else [wght,100]); return f
def rgb(h): h=h.lstrip('#'); return tuple(int(h[i:i+2],16) for i in(0,2,4))
def lum(h):
    v=[(c/255)/12.92 if c/255<=.03928 else ((c/255+.055)/1.055)**2.4 for c in rgb(h)]; return .2126*v[0]+.7152*v[1]+.0722*v[2]
def cr(a,b): a,b=sorted((lum(a),lum(b)),reverse=True); return (a+.05)/(b+.05)
def ink(bg): return INK if cr(bg,INK)>=cr(bg,WHITE) else WHITE
def mix(a,b,t): a,b=rgb(a),rgb(b); return '#%02x%02x%02x'%tuple(round(x+(y-x)*t) for x,y in zip(a,b))
def runs(s):  # split into (is_deva, text)
    return [(bool(re.match('[\u0900-\u097F]',p)),p) for p in re.findall('[\u0900-\u097F][\u0900-\u097F ]*[\u0900-\u097F]|[\u0900-\u097F]|[^\u0900-\u097F]+',s)]
def tw(s,name,size,w=700): return sum(font('deva' if d else name,size,w).getlength(p) for d,p in runs(s))
def dt(d,x,y,s,name,size,fill,w=700):  # y = baseline
    for dv,p in runs(s):
        f=font('deva' if dv else name,size,w); d.text((x,y),p,font=f,fill=fill,anchor='ls'); x+=f.getlength(p)
    return x
def wrap(s,name,size,maxw,w=700):
    out=[]
    for para in s.split('\n'):
        cur=''
        for word in para.split(' '):
            t=(cur+' '+word).strip()
            if tw(t,name,size,w)<=maxw or not cur: cur=t
            else: out.append(cur); cur=word
        out.append(cur)
    return out
def rr(size,rad,fill,outline=None,ow=0):
    S=2; im=Image.new('RGBA',(size[0]*S,size[1]*S)); ImageDraw.Draw(im).rounded_rectangle((0,0,size[0]*S-1,size[1]*S-1),rad*S,fill=fill,outline=outline,width=ow*S)
    return im.resize(size,Image.LANCZOS)
def text_block(s,name,size,maxw,fill,lh=1.3,w=700):
    L=wrap(s,name,size,maxw,w); W=math.ceil(max(tw(l,name,size,w) for l in L))+8; H=math.ceil(len(L)*size*lh)
    im=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(im)
    for i,l in enumerate(L): dt(d,2,i*size*lh+size*(lh/2+.36),l,name,size,fill,w)
    return im
def title_block(s,size,maxw,fill,hl,lh=1.12):
    """'*words*' get a marker box behind them"""
    toks=[];on=False
    for part in re.split(r'(\*)',s):
        if part=='*': on=not on; continue
        toks+=[(x,on) for x in part.split(' ') if x]
    f=font('pop',size); sp=f.getlength(' '); lines=[[]]; x=0
    for t,o in toks:
        l=f.getlength(t)
        if x and x+l>maxw: lines.append([]); x=0
        lines[-1].append((t,o)); x+=l+sp
    pad=int(size*.14); H=int(len(lines)*size*lh+pad*2); W=int(max(sum(f.getlength(t)+sp for t,_ in l) for l in lines))+pad*2+4
    im=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(im)
    for i,l in enumerate(lines):
        y0=pad+i*size*lh; base=y0+size*.86
        x=pad; segs=[]
        for t,o in l:
            w=f.getlength(t)
            if o:
                if segs and segs[-1][2]: segs[-1][1]=x+w
                else: segs.append([x,x+w,True])
            elif segs: segs[-1][2]=False
            x+=w+sp
        for a,b,_ in segs: 
            box=rr((int(b-a+pad*2),int(size*1.08)),int(size*.16),hl); im.alpha_composite(box,(int(a-pad),int(y0+size*.01)))
        x=pad
        for t,o in l: d.text((x,base),t,font=f,fill=ink(hl) if o else fill,anchor='ls'); x+=f.getlength(t)+sp
    return im
def shadowed(im,off=12,col=INK):
    a=im.getchannel('A'); sh=Image.new('RGBA',im.size,col); sh.putalpha(a)
    o=Image.new('RGBA',(im.width+off,im.height+off)); o.alpha_composite(sh,(off,off)); o.alpha_composite(im,(0,0)); return o
def pill(s,size,bg,name='dm',pad=(30,16),w=800,border=None):
    f=tw(s,name,size,w); W=int(f+pad[0]*2); H=int(size*1.2+pad[1]*2); im=rr((W,H),H//2,bg,border,4 if border else 0)
    dt(ImageDraw.Draw(im),pad[0],H/2+size*.35,s,name,size,ink(bg),w); return im
def button(s,size,bg,pad=(56,34)):
    """chunky CTA button with an arrow in a circle"""
    f=font('pop',size); tx=f.getlength(s); r=int(size*.72); W=int(tx+pad[0]*2+r*2+28); H=int(size*1.1+pad[1]*2)
    im=rr((W,H),H//2,bg,INK,6); d=ImageDraw.Draw(im); d.text((pad[0],H/2+size*.35),s,font=f,fill=ink(bg),anchor='ls')
    S=3; c=Image.new('RGBA',(r*2*S,r*2*S)); q=ImageDraw.Draw(c); R=r*S; q.ellipse((0,0,2*R-1,2*R-1),fill=INK); lw=int(R*.2)
    q.line((R*.5,R,R*1.4,R),fill=WHITE,width=lw); q.line((R*1.02,R*.6,R*1.45,R,R*1.02,R*1.4),fill=WHITE,width=lw,joint='curve')
    im.alpha_composite(c.resize((r*2,r*2),Image.LANCZOS),(W-r*2-int(pad[1]*.75),H//2-r)); return shadowed(im,12)
@lru_cache(None)
def emoji(n,size,rot=0,outline=10):
    e=Image.open(emoji_file(n)).convert('RGBA'); e=e.crop(e.getbbox()); k=size/max(e.size); e=e.resize((round(e.width*k),round(e.height*k)),Image.LANCZOS)
    p=outline+6; im=Image.new('RGBA',(e.width+2*p,e.height+2*p)); im.alpha_composite(e,(p,p))
    if outline:
        a=im.getchannel('A').filter(ImageFilter.GaussianBlur(outline*.55)).point(lambda v:255 if v>24 else v*10).filter(ImageFilter.GaussianBlur(1))
        st=Image.new('RGBA',im.size,WHITE); st.putalpha(a); st.alpha_composite(im); im=st
    return im.rotate(rot,Image.BICUBIC,expand=True)
def bg(W,H,c,style,seed=0):
    S=2; im=Image.new('RGB',(W*S,H*S),c); d=ImageDraw.Draw(im); R=random.Random(seed); lt=mix(c,WHITE,.22); dk=mix(c,INK,.10); w,h=W*S,H*S
    if style=='blobs':
        for cx,cy,r,col in((w*.95,h*.1,w*.42,lt),(w*.02,h*.98,w*.38,lt),(w*.9,h*.9,w*.16,dk),(w*.06,h*.3,w*.06,dk)): d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=col)
    elif style=='rays':
        cx,cy=w*.72,h*.27; n=14
        for i in range(n):
            a=2*math.pi*i/n+seed*.1; b=a+math.pi/n; L=w*3
            d.polygon([(cx,cy),(cx+L*math.cos(a),cy+L*math.sin(a)),(cx+L*math.cos(b),cy+L*math.sin(b))],fill=mix(c,WHITE,.18))
    elif style=='dots':
        st=w//22
        for i in range(24):
            for j in range(int(h/st)+2):
                t=max(0,(i/22)+(1-j*st/h)-.95); r=st*.46*min(1,t*1.4)
                if r>2: x=i*st+(j%2)*st/2; y=j*st; d.ellipse((x-r,y-r,x+r,y+r),fill=lt)
                t=max(0,(1-i/22)+(j*st/h)-1.45); r=st*.46*min(1,t*1.8)
                if r>2: x=i*st+(j%2)*st/2; y=j*st; d.ellipse((x-r,y-r,x+r,y+r),fill=dk)
    elif style=='stripes':
        st=w//8
        for i in range(-20,40,2): d.polygon([(i*st,0),((i+1)*st,0),((i+1)*st-h*.5,h),(i*st-h*.5,h)],fill=mix(c,WHITE,.09))
    elif style=='waves':
        for k,(y0,col) in enumerate(((.74,mix(c,WHITE,.16)),(.82,mix(c,WHITE,.32)),(.90,mix(c,INK,.10)))):
            pts=[(x,h*y0+math.sin(x/w*2*math.pi*1.5+k*1.9+seed)*h*.018) for x in range(0,w+20,20)]; d.polygon(pts+[(w,h),(0,h)],fill=col)
        r=w*.3; d.ellipse((w*.92-r,h*.07-r,w*.92+r,h*.07+r),fill=mix(c,WHITE,.2))
    elif style=='confetti':
        pal=['#FFD23F','#FFFFFF','#2EC4B6','#FF7A45','#7B5CFF','#FF3D81']
        pal=[p for p in pal if cr(p,c)>1.25]
        for i in range(int(260*H/1350)):
            x,y=R.random()*w,R.random()*h
            if w*.04<x<w*.9 and h*.13<y<h*.84: continue
            s=R.choice([14,20,26])*S/1.4; a=R.random()*6.28; col=R.choice(pal)
            if R.random()<.4: d.ellipse((x-s*.5,y-s*.5,x+s*.5,y+s*.5),fill=col)
            else:
                u,v=(math.cos(a)*s,math.sin(a)*s),(-math.sin(a)*s*.35,math.cos(a)*s*.35); d.polygon([(x+u[0]+v[0],y+u[1]+v[1]),(x-u[0]+v[0],y-u[1]+v[1]),(x-u[0]-v[0],y-u[1]-v[1]),(x+u[0]-v[0],y+u[1]-v[1])],fill=col)
    elif style=='check':
        st=w//12; y0=h-st*2
        for i in range(12):
            for j in range(2): d.rectangle((i*st,y0+j*st,(i+1)*st,y0+(j+1)*st),fill=WHITE if (i+j)%2 else mix(c,INK,.15))
        r=w*.34; d.ellipse((w*.86-r,h*.14-r,w*.86+r,h*.14+r),fill=lt); r=w*.25; d.ellipse((w*.86-r,h*.14-r,w*.86+r,h*.14+r),fill=mix(c,WHITE,.38))
    return im.resize((W,H),Image.LANCZOS).convert('RGBA')
def brand(im,c,top,left,text='AI EVERYTHING'):
    b0=pill(text,28,INK if ink(c)==INK else WHITE,pad=(26,13)); b=rr((b0.width+26,b0.height),b0.height//2,INK if ink(c)==INK else WHITE); b.alpha_composite(b0,(26,0)); d=ImageDraw.Draw(b); y=b.height//2; d.ellipse((22,y-8,38,y+8),fill='#D4FF3A' if ink(c)==INK else '#FF3D81'); im.alpha_composite(b,(left,top)); return b
CTA=('Start learning free','ai-everything.org','First module free, no card needed')
