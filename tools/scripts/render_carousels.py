"""Render carousel slides (1080x1350 JPEG) from content/carousels.json. See README.md for the fields.

Usage: python3 scripts/render_carousels.py <post id> [<post id> ...]   (no id = every post in the file)
Prints OVERFLOW when a slide has too much text: shorten that slide.
"""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from look import *
ROOT=Path(__file__).resolve().parent.parent
W,H=1080,1350; L=80; MW=W-2*L
def paste(im,l,x,y): im.alpha_composite(l,(int(x),int(y)))
def frame(c,style,i,n,seed,top='AI EVERYTHING'):
    im=bg(W,H,c,style,seed); brand(im,c,64,L,top)
    p=pill(f'{i}/{n}',28,mix(c,WHITE,.45) if ink(c)==INK else WHITE,pad=(24,13)); paste(im,p,W-L-p.width,64)
    return im
def foot(im,c,style,last):
    y=H-64-64
    if style=='check': h=pill('@aieverything2027',28,INK,pad=(24,13),w=700); paste(im,h,L,y)
    else: dt(ImageDraw.Draw(im),L,y+42,'@aieverything2027','dm',30,ink(c),700)
    if not last:
        b=pill('Swipe  →',30,INK if ink(c)==INK or style=='check' else WHITE,pad=(30,14)); paste(im,b,W-L-b.width,y-2)
def fit(s,mx,mn,k,hl):
    for z in range(mx,mn-1,-2):
        if font('pop',z).getlength(s)<=MW+6: break
    else: z=mx
    return title_block(s,z,MW+10,k,hl)
def render(post,index):
    cid=post['id']; sl=post['slides']; n=len(sl); d=ROOT/'out'/'carousels'/cid; d.mkdir(parents=True,exist_ok=True); style,pal=theme(post,index)
    for i,s in enumerate(sl,1):
        c=pal[(i-1)%len(pal)]
        if i==n and c==pal[0]: c=pal[2]
        k=ink(c); im=frame(c,style,i,n,i,post.get('series','AI EVERYTHING')); hl=HL if cr(HL,c)>1.5 else WHITE; em=s.get('emoji') or s['type']=='recap' or print('no emoji set:',cid,'slide',i) or 'sparkles'
        if s['type']=='cover':
            e=emoji(em,540 if len(marked(s['title']))<34 else 470,-8,14); paste(im,e,W-e.width-50,130 if style!='check' else 110)
            kp=shadowed(pill(s['kicker'],32,hl,pad=(28,14),border=INK),7)
            ti=title_block(marked(s['title']),112,MW+10,k,hl); su=text_block(fix(s['sub']),'dm',46,MW,k,1.3,700)
            y=H-(170 if style!='check' else 200)-su.height-26-ti.height-24-kp.height; paste(im,kp,L,y); y+=kp.height+20; paste(im,ti,L-15,y); y+=ti.height+14; paste(im,su,L,y)
        elif s['type'] in ('tip','tool'):
            pr=s.get('prompt'); body=s.get('body','') if s['type']=='tip' else 'Best for: '+s['best']+'. '+s['body']
            plain='n' not in s; e=emoji(em,400 if plain and not pr else 285,[-8,7][i%2],12)
            if plain: num=shadowed(pill(fix(s['kicker']),32,hl,pad=(26,14),border=INK),7)
            else: num=Image.new('RGBA',(150,150)); num.alpha_composite(rr((150,150),75,hl,INK,6)); ImageDraw.Draw(num).text((75,104),str(int(s['n'])),font=font('pop',84),fill=INK,anchor='ms'); num=shadowed(num,9)
            ti=fit(fix(s['title']),86,72,k,hl); bo=text_block(fix(body),'dm',54 if plain else 48,MW,k,1.34 if plain else 1.3,600) if body else Image.new('RGBA',(1,1)); card=None
            if pr:
                tx=text_block(fix(pr),'dm',48,MW-96,INK,1.34,600); card=shadowed(rr((MW,tx.height+110),40,WHITE,INK,6),14); card.alpha_composite(tx,(46,66))
                lab=pill(s.get('label','TRY THIS PROMPT'),28,c if cr(c,WHITE)>1.4 else INK,pad=(24,11),border=INK)
                box=Image.new('RGBA',(card.width,card.height+28)); box.alpha_composite(card,(0,28)); box.alpha_composite(lab,(40,0)); card=box
            top=max(e.height,num.height); hgt=top+10+ti.height+8+bo.height+(44+card.height if card else 0); bt=(215 if style=='check' else 165); y=140+max(0,(H-140-bt-hgt)//2)
            paste(im,e,W-L-e.width+10,y); paste(im,num,L,y+top-num.height-6); y+=top+10; paste(im,ti,L-12,y); y+=ti.height+8; paste(im,bo,L,y); y+=bo.height+44
            if card: paste(im,card,L,y); y+=card.height
            if y>H-bt+15: print('OVERFLOW',cid,i,y)
        elif s['type']=='recap':
            ti=title_block(marked(s['title']),84,MW+10,k,hl); y=150; paste(im,ti,L-14,y); y+=ti.height+14; d2=ImageDraw.Draw(im)
            for j,t in enumerate(s['items']):  # two columns, read across
                x,yy=L+(j%2)*((MW+20)//2),y+(j//2)*74; num=rr((52,52),26,hl,INK,4); ImageDraw.Draw(num).text((26,37),str(j+1),font=font('pop',28),fill=INK,anchor='ms'); paste(im,num,x,yy); dt(d2,x+66,yy+39,fix(t),'dm',38,k,700)
            y+=(len(s['items'])+1)//2*74+26; su=text_block(fix(s['sub']),'dm',46,MW,k,1.3,700); bt=button(CTA[0],58,HL,pad=(54,36)); ad=pill(CTA[1],46,WHITE,pad=(34,14),border=INK); un=text_block(CTA[2],'dm',38,MW,k,1.3,600)
            for im2,g in((su,20),(bt,26),(ad,12),(un,0)): paste(im,im2,L,y); y+=im2.height+g
            if y>H-150: print('OVERFLOW',cid,i,y)
        else:
            e=emoji(em,300,-6,13); ti=title_block(marked(s['title']),100,MW+10,k,hl); su=text_block(fix(s['sub']),'dm',46,MW,k,1.3,600)
            bt=button(CTA[0],58,HL,pad=(54,36)); un=text_block(CTA[2],'dm',38,MW,k,1.3,600); ad=pill(CTA[1],46,WHITE,pad=(34,14),border=INK)
            hgt=e.height+ti.height+su.height+bt.height+ad.height+un.height+62; y=125+max(0,(H-125-(205 if style=='check' else 160)-hgt)//2)
            paste(im,e,W-L-e.width,y); y+=e.height-20; paste(im,ti,L-14,y); y+=ti.height+6; paste(im,su,L,y); y+=su.height+38; paste(im,bt,L,y); y+=bt.height+26; paste(im,ad,L,y); y+=ad.height+12; paste(im,un,L,y); y+=un.height
            if y>H-(195 if style=='check' else 150): print('OVERFLOW',cid,i,y)
        foot(im,c,style,i==n); im.convert('RGB').save(d/f'{i:02d}.jpg','JPEG',quality=92,optimize=True)
    print('rendered',cid,n,'slides')
if __name__=='__main__':
    data=json.loads((ROOT/'content'/'carousels.json').read_text()); only=sys.argv[1:]
    for o in only: assert any(p['id']==o for p in data),f'no post {o}'
    for index,post in enumerate(data):
        if not only or post['id'] in only: render(post,index)
