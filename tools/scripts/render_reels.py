"""Render Reels (1080x1920, 30fps MP4) from content/reels.json. See README.md for the fields.

Usage: python3 scripts/render_reels.py <reel id> [<reel id> ...]   (no id = every Reel in the file)
Needs Pillow, numpy and ffmpeg. Several ids are fastest run as separate processes.
Prints OVERFLOW when a scene has too much text: shorten that scene.
"""
import sys, json, subprocess
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from look import *
ROOT=Path(__file__).resolve().parent.parent
W,H=1080,1920; L=84; MW=1080-84-150; FPS=30; TOP,BOT=250,1500  # text stays clear of Instagram's own buttons
def ease(t):  # back-out pop
    t=max(0,min(1,t)); c=1.70158*1.15; return 1+(c+1)*(t-1)**3+c*(t-1)**2
def bubble(txts,fillc,name='dm',size=50,w=600,wd=MW,tail='r'):
    ims=[text_block(fix(t),name,size,wd-76,ink(fillc),1.34,w) for t in txts]; iw=max(i.width for i in ims); h=sum(i.height for i in ims)+8*(len(ims)-1)
    return ims,(iw+76,h+60)
def scene(sc,k,style,pal):
    """returns bg, list of (layer,x,y,t0,t1,anim)"""
    c=pal[k%len(pal)]; kk=ink(c); hl=HL if cr(HL,c)>1.5 else WHITE; b=bg(W,H,c,style,k+3); brand(b,c,150,L); els=[]
    def stack(items,gap,top=TOP,bot=BOT):
        h=sum(i[0].height for i in items)+gap*(len(items)-1); y=top+max(0,(bot-top-h)//2)
        if y+h>bot+15: print('OVERFLOW scene',k+1,y+h)
        for im,x,t0,an in items: els.append((im,x,y,t0,99,an)); y+=im.height+gap
    em=lambda s,rot=-7: emoji(sc.get('emoji') or print('no emoji set: scene',k+1) or 'sparkles',s,rot,13); t=sc['type']
    if t=='hook':
        e=em(480); stack([(e,(W-e.width)//2+110,-1,'bob'),(shadowed(pill(fix(sc.get('tag') or 'AI TIP'),40,hl,pad=(34,16),border=INK),8),L,-1,'s'),(title_block(marked(sc['title']),112,MW+20,kk,hl),L-15,-1,'s')],26)
    elif t=='chat':
        e=em(230,6); lab=shadowed(pill(fix(sc['label']),42,hl,pad=(30,14),border=INK),8); head=Image.new('RGBA',(W,e.height)); 
        words=fix(sc['user']).split(' '); full=text_block(fix(sc['user']),'dm',50,MW-76,INK,1.34,600); uw,uh=MW,full.height+60
        box=shadowed(rr((uw,uh),40,WHITE,INK,6),12); ims,(aw,ah)=bubble(sc['ai'],INK,wd=MW,size=56 if re.search('[\u0900-\u097F]',''.join(sc['ai'])) else 50); aw=max(aw,420)
        note=text_block(fix(sc['note']),'dm',42,MW,kk,1.3,800)
        hgt=e.height+10+box.height+34+ah+18+note.height; y=TOP+max(0,(BOT-TOP-hgt)//2)
        if y+hgt>BOT: print('OVERFLOW chat',y+hgt)
        els+= [(e,W-150-e.width,y,0,99,'pop'),(lab,L,y+e.height-lab.height-16,0,99,'pop')]; y+=e.height+10; els.append((box,L,y,.12,99,'pop'))
        # typewriter: reveal words on the final wrapped layout
        Ls=wrap(fix(sc['user']),'dm',50,MW-76,600); tot=sum(len(l.split(' ')) for l in Ls); steps=12; T0,T1=.35,1.75
        for s in range(1,steps+1):
            n=round(tot*s/steps); im=Image.new('RGBA',full.size); d=ImageDraw.Draw(im); q=0
            for i,l in enumerate(Ls):
                ws=l.split(' '); part=' '.join(ws[:max(0,n-q)]); q+=len(ws)
                if part: dt(d,2,i*50*1.34+50*(.67+.36),part,'dm',50,INK,600)
            t0=T0+(T1-T0)*(s-1)/steps; t1=T0+(T1-T0)*s/steps if s<steps else 99; els.append((im,L+36,y+30,t0,t1,'none'))
        y+=box.height+34; dots=rr((190,100),40,INK)
        for j in range(3): ImageDraw.Draw(dots).ellipse((46+j*36,40,66+j*36,60),fill=WHITE)
        els.append((dots,L,y,1.9,2.4,'pop')); els.append((rr((aw,ah),40,INK),L,y,2.4,99,'pop')); yy=y+30
        for j,im in enumerate(ims): els.append((im,L+36,yy,2.5+j*.4,99,'slide')); yy+=im.height+8
        els.append((note,L+4,y+ah+18,2.5+len(ims)*.4,99,'slide'))
    elif t=='step':
        e=em(400); n=Image.new('RGBA',(170,170)); n.alpha_composite(rr((170,170),85,hl,INK,7)); ImageDraw.Draw(n).text((85,119),str(int(sc['n'])),font=font('pop',98),fill=INK,anchor='ms')
        stack([(e,(W-e.width)//2+120,0,'bob'),(shadowed(n,10),L,.1,'pop'),(title_block(fix(sc['title']),104,MW+20,kk,hl),L-14,.2,'slide'),(text_block(fix(sc['sub']),'dm',54,MW,kk,1.3,600),L,.5,'slide')],22)
    elif t=='big':
        sub=sc.get('sub'); e=em(420,8); it=[(e,(W-e.width)//2+120,0,'bob'),(title_block(marked(sc['title']),100,MW+20,kk,hl),L-14,.12,'slide')]
        if sub: it.append((text_block(fix(sub),'dm',56,MW,kk,1.3,700),L,.5,'slide'))
        stack(it,30)
    else:
        e=em(290); stack([(e,(W-e.width)//2+150,0,'bob'),(title_block(marked(sc['title']),92,MW+20,kk,hl),L-14,.08,'slide'),(button(CTA[0],62,HL,pad=(54,38)),L,.35,'pulse'),(pill(CTA[1],52,WHITE,pad=(38,16),border=INK),L,.5,'slide'),(text_block(CTA[2],'dm',42,MW,kk,1.3,700),L,.6,'slide'),(text_block('Follow @aieverything2027','dm',42,MW,kk,1.3,800),L,.7,'slide')],20)
    return b,els
def draw(b,els,t):
    im=b.copy()
    for l,x,y,t0,t1,an in els:
        if t<t0 or t>=t1: continue
        u=t-t0
        if an in('pop','bob','pulse'):
            s=1.0 if t0<0 else ease(u/.3); 
            if an=='pulse' and u>.6: s=1+.035*math.sin((u-.6)*2*math.pi*1.25)
            dy=math.sin(t*2*math.pi*.55)*12 if an=='bob' else 0
            if s<=.05: continue
            if abs(s-1)>.002:
                z=l.resize((max(1,round(l.width*s)),max(1,round(l.height*s))),Image.BILINEAR); px,py=x+(l.width-z.width)/2,y+(l.height-z.height)/2+dy
            else: z,px,py=l,x,y+dy
            X,Y=int(px),int(py); cx,cy=max(0,-X),max(0,-Y); im.alpha_composite(z,(max(0,X),max(0,Y)),(cx,cy))
        elif an=='slide':
            p=min(1,u/.25); q=1-(1-p)**3; z=l
            if p<1: z=l.copy(); z.putalpha(l.getchannel('A').point(lambda v:int(v*q)))
            im.alpha_composite(z,(int(x),int(y+(1-q)*50)))
        else: im.alpha_composite(l,(int(x),int(y)))
    return im.convert('RGB')
def make_music(path, seconds):
    """Original, royalty-free soft beat (numpy synthesis): pad chords, kick, hats."""
    import numpy as np, wave
    sr = 44100; n = int(sr * seconds); t = np.arange(n) / sr
    bpm = 100; beat = 60 / bpm
    out = np.zeros(n)
    chords = [[220.0, 261.63, 329.63], [174.61, 220.0, 261.63], [196.0, 246.94, 293.66], [164.81, 207.65, 246.94]]
    bar = beat * 4
    for ci in range(int(seconds / bar) + 1):
        s = int(ci * bar * sr); e = min(n, int((ci + 1) * bar * sr))
        if s >= n: break
        tt = t[s:e] - ci * bar
        env = np.minimum(1, tt / 0.3) * np.minimum(1, (bar - tt) / 0.3)
        for f in chords[ci % 4]:
            out[s:e] += 0.06 * env * (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * 2 * f * tt))
    for bi in range(int(seconds / beat) + 1):
        s = int(bi * beat * sr)
        if s >= n: break
        L = min(int(0.25 * sr), n - s); tt = np.arange(L) / sr
        if bi % 2 == 0:  # kick
            out[s:s+L] += 0.35 * np.sin(2 * np.pi * (50 + 80 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 12)
        h = s + int(beat / 2 * sr)  # offbeat hat
        if h < n:
            Lh = min(int(0.05 * sr), n - h)
            out[h:h+Lh] += 0.05 * np.random.default_rng(bi).standard_normal(Lh) * np.exp(-np.arange(Lh) / sr * 80)
    fade = int(1.0 * sr); out[-fade:] *= np.linspace(1, 0, fade)
    out = out / max(1e-9, np.abs(out).max()) * 0.6
    pcm = (out * 32767).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes())
def build(reel,index):
    rid=reel['id']; style,pal=theme(reel,index); d=ROOT/'out'/'reels'/rid; d.mkdir(parents=True,exist_ok=True); total=sum(s['dur'] for s in reel['scenes']); make_music(d/'music.wav',total)
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',str(d/'music.wav'),'-map','0:v','-map','1:a',
        '-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-crf','19','-preset','veryfast','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',
        '-c:a','aac','-b:a','128k','-ar','44100','-t',f'{total:.3f}','-movflags','+faststart',str(d/'reel.mp4')],stdin=subprocess.PIPE)
    prev=None; f=0
    for k,sc in enumerate(reel['scenes']):
        b,els=scene(sc,k,style,pal); n=round(sc['dur']*FPS)
        for i in range(n):
            im=draw(b,els,i/FPS)
            if prev is not None and i<7:  # the next scene slides over the last one
                q=1-(1-(i+1)/8)**3; o=prev.copy(); o.paste(im,(int(W*(1-q)),0)); im=o
            p.stdin.write(im.tobytes()); f+=1
            if f==46: im.save(d/'cover.jpg','JPEG',quality=92)  # 1.5 s, same as thumb_offset_ms
        prev=draw(b,els,(n-1)/FPS)
    p.stdin.close()
    if p.wait(): raise SystemExit(f'ffmpeg failed on {rid}')
    (d/'music.wav').unlink(); print('built',rid,f'{total:.1f}s')
if __name__=='__main__':
    data=json.loads((ROOT/'content'/'reels.json').read_text()); only=sys.argv[1:]
    for o in only: assert any(r['id']==o for r in data),f'no Reel {o}'
    for index,reel in enumerate(data):
        if not only or reel['id'] in only: build(reel,index)
