"""making-of (wide), promo (tall), teaser (tall). mk_film.py wide|tall|teaser out.mp4  |  mk_film.py wide still t,t,t outdir"""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'film'))
import sys,os,re,glob,subprocess,textwrap,numpy as np
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from multiprocessing import Pool
from edl import *
KIND=sys.argv[1]; WIDE=KIND=='wide'; W,H=(1920,1080) if WIDE else (1080,1920); FPS=24
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PR=BUILD+'/promo'; FT='/usr/share/fonts/truetype/nanum/'; EB=FT+'NanumSquareEB.ttf'; BD=FT+'NanumSquareB.ttf'; MJ=FT+'NanumMyeongjoExtraBold.ttf'; CO=FT+'NanumGothicCodingBold.ttf'
NAVY=np.array([9,16,34],np.float32); AMB=(255,205,70); WHT=(247,244,236)
@lru_cache(64)
def fo(p,s): return ImageFont.truetype(p,s)
def sm(a,b,x): x=min(1,max(0,(x-a)/(b-a))); return x*x*(3-2*x)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
VIG=(1-.30*np.clip((((xx-W/2)/(W/2))**2*.8+((yy-H/2)/(H/2))**2*.6),0,2)**1.4)[...,None]
GR=[np.random.RandomState(k).normal(size=(H,W)).astype(np.float32)[...,None] for k in range(4)]
SH_T=np.clip(1-(yy-H*.30)/(H*.16),0,1)[...,None]; SH_B=np.clip((yy-H*.80)/(H*.12),0,1)[...,None]
def cover(im,w=W,h=H,cx=.5,cy=.5,z=1.):
    k=max(w/im.width,h/im.height)*z; iw,ih=w/k,h/k; x0=(im.width-iw)*cx; y0=(im.height-ih)*cy
    return im.resize((w,h),Image.LANCZOS,box=(x0,y0,x0+iw,y0+ih))
def grade(im,mode='fz'):
    im=im.filter(ImageFilter.UnsharpMask(1.6,55,2)); x=np.asarray(im,np.float32)/255
    if mode in('wire','raw'): return x*1.15 if mode=='wire' else x
    s=im.resize((im.width//8,im.height//8),Image.BILINEAR); b=np.clip(np.asarray(s,np.float32)/255-.62,0,1); b=Image.fromarray((np.clip(b*2,0,1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6)).resize(im.size,Image.BICUBIC); x=x+np.asarray(b,np.float32)/255*.28
    if mode=='past': l=x@np.array([.3,.59,.11],np.float32); l=l[...,None]; r=np.clip((x[...,:1]-np.maximum(x[...,1:2],x[...,2:3])-.18)*4,0,1); x=l+(x-l)*(.42+.58*r); x=x*np.array([1.07,1,.89],np.float32); x=.022+1.3*np.clip(x,0,2)**.84
    elif mode=='dawn': x=.012+1.10*np.clip(x,0,2)**.96
    else: x=.012+1.24*np.clip(x,0,2)**.82
    if mode=='fz': x=x*np.array([.95,1.01,1.07],np.float32)
    l=(x@np.array([.3,.59,.11],np.float32))[...,None]; x=l+(x-l)*1.06
    return np.where(x>.7,.7+.3*np.tanh((x-.7)/.3*.85),x)
def mode(n): return 'past' if PAST.get(n) else 'dawn' if n in('A5','A6') else 'fz' if n[0]=='L' else 'nt'
@lru_cache(24)
def film(n,i,gm=None,w=W,h=H,cx=.5,cy=.5,z=1.):
    N=round(DUR[n]*12); im=Image.open(f'{BUILD}/frames/{n}/{min(max(0,i),N-1):04d}.png').convert('RGB'); return grade(cover(im,w,h,cx,cy,z),gm or mode(n))
def band(n,i,gm=None):    # 2.35 film frame, letterboxed
    x=np.zeros((H,W,3),np.float32)+.012; h=round(W*476/1120); 
    if PAST.get(n): w=round(h*640/476); y=(H-h)//2; X=(W-w)//2; x[y:y+h,X:X+w]=film(n,i,gm,w,h); return x
    y=(H-h)//2; x[y:y+h]=film(n,i,gm,W,h); return x
MDIR=PR+('/mh' if WIDE else '/mv')
@lru_cache(None)
def seqd(d): 
    a={int(os.path.basename(p)[:4])*2:p for p in glob.glob(f'{MDIR}/{d}/*.png')}; a.update({int(os.path.basename(p)[:4])*2+1:p for p in glob.glob(f'{MDIR}/{d}_h/*.png')}); return a,sorted(a)
@lru_cache(12)
def mk(d,k2):
    a,K=seqd(d); k=min(K,key=lambda q:(abs(q-k2),q)); return grade(cover(Image.open(a[k]).convert('RGB')),{'wire':'wire'}.get(d,'nt' if d=='puppet' else 'fz'))
@lru_cache(8)
def vert(n,i):
    p=f'{PR}/v/{n}/{i:04d}.png'; L=sorted(glob.glob(f'{PR}/v/{n}/*.png')); p=p if p in L else min(L,key=lambda q:abs(int(q[-8:-4])-i)); return grade(cover(Image.open(p).convert('RGB')),mode(n))
@lru_cache(8)
def early(f): return grade(cover(Image.open(f'{R}/images/early/{f}.png').convert('RGB'),W,H) if not WIDE else cover(Image.open(f'{R}/images/early/{f}.png').convert('RGB'),W,H),'raw' if f=='c0' else 'nt')
def over(x,rgba,o=1.,dx=0,dy=0):
    A=rgba if (dx==0 and dy==0) else np.roll(rgba,(dy,dx),(0,1)); a=A[...,3:]*o; return x*(1-a)+A[...,:3]*a
@lru_cache(64)
def txt(lines,y,x=None,al='m',shadow=True):
    """lines: ((str,font,size,color),...) ; y = top"""
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); yy_=y
    for s,f,sz,c in lines:
        F=fo(f,sz); X=W//2 if x is None else x
        d.text((X,yy_+sz*.62),s,font=F,fill=tuple(c)+(255,),anchor=al+'m',stroke_width=max(2,sz//14) if shadow else 0,stroke_fill=(6,11,24,255)); yy_+=int(sz*1.30)
    if shadow:
        b=im.filter(ImageFilter.GaussianBlur(10)); q=np.asarray(b,np.float32)/255; q=np.dstack([np.zeros((H,W,3),np.float32)+.02,np.clip(q[...,3]*1.1,0,.75)]); t=np.asarray(im,np.float32)/255; a=t[...,3:]; o=a+q[...,3:]*(1-a); c=(t[...,:3]*a+q[...,:3]*q[...,3:]*(1-a))/np.maximum(o,1e-6); return np.dstack([c,o])
    return np.asarray(im,np.float32)/255
def cap(x,t,a,b,*L,y=None,al='m',X=None):
    """caption: L=(text[,color]) lines"""
    if not a<=t<b: return x
    sz=58 if WIDE else 80; rows=tuple((s,EB,sz,c) for s,c in ((q if isinstance(q,tuple) else (q,WHT)) for q in L)); n=len(rows)
    y=y if y is not None else (int(H*.955-n*sz*1.30) if WIDE else int(H*.155)); o=sm(a,a+.25,t)*(1-sm(b-.2,b,t)); sh=SH_B if WIDE else SH_T
    x=x*(1-.55*sh*o); return over(x,txt(rows,y,X,al),o,0,int(14*(1-sm(a,a+.3,t))))
def lab(x,t,a,b,num,s):
    if not a<=t<b: return x
    o=sm(a,a+.2,t)*(1-sm(b-.15,b,t)); k=('lab',num,s)
    return over(x,label(num,s),o)
@lru_cache(16)
def label(num,s):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); F=fo(EB,52 if WIDE else 60); X,Y=(84,74) if WIDE else (int(W/2-(d.textlength(s,font=F)+118)/2),int(H*.335)); h=88 if WIDE else 100
    w=d.textlength(s,font=F)+h+58; d.rounded_rectangle((X,Y,X+w,Y+h),h/2,fill=(8,14,30,215)); d.ellipse((X+10,Y+10,X+h-10,Y+h-10),fill=AMB+(255,)); d.text((X+h/2,Y+h/2+1),str(num),font=fo(EB,46 if WIDE else 52),fill=(10,16,32,255),anchor='mm'); d.text((X+h+14,Y+h/2+2),s,font=F,fill=WHT+(255,),anchor='lm'); return np.asarray(im,np.float32)/255
def src(name,fn='shots.py'):
    t=open(f'{R}/film/{fn}').read(); i=t.index(name); return t[i:]
def code_l1():
    b=src("@shot('L1',7)").split('\n')[:3]; out=[b[0],b[1]]; body=b[2].strip().split('; ')
    return out+['    '+q for q in body]
CODE=code_l1(); 
CARVE=[l for l in src('def carver(dist):').split('\n')[7:9]]
CARVE=[q.strip() for l in CARVE for q in l.split('; ')][:6]
TOK=re.compile(r"('[^']*')|(\b\d*\.?\d+\b|-?\.\d+)|(\bdef\b|@shot|\blambda\b|\breturn\b)|(\w+(?=\())|([^\w]|\w+)")
def codepanel(lines,n,box,sz,lead=1.42,title='shots.py'):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); x0,y0,x1,y1=box; d.rounded_rectangle(box,22,fill=(12,20,40,240),outline=(60,80,120,255),width=2); d.text((x0+34,y0+36),title,font=fo(CO,int(sz*.8)),fill=(130,150,185,255),anchor='lm'); F=fo(CO,sz); y=y0+36+sz*1.25; left=n
    cw=F.getlength('0'); mx=int((x1-x0-68)/cw)
    for l in lines:
        ls=[l[:mx]]+[('        '+q) for q in textwrap.wrap(l[mx:],mx-8)] if len(l)>mx else [l]
        for q in ls:
            x=x0+34; s=q[:max(0,left)]; left-=len(q)
            for m in TOK.finditer(s):
                c=(255,170,120) if m[1] else (120,215,255) if m[2] else (255,205,70) if m[3] else (170,230,170) if m[4] else (225,230,240); d.text((x,y),m[0],font=F,fill=c+(255,),anchor='lm'); x+=F.getlength(m[0])
            if 0<=left+len(q)<len(q) or (left==0): d.rectangle((x+2,y-sz*.5,x+sz*.5,y+sz*.5),fill=AMB+(255,))
            y+=sz*lead
            if left<=0: break
        if left<=0: break
    return np.asarray(im,np.float32)/255
def card(x,img,x0,y0,o=1.,r=20,br=(1,1,1)):
    h,w=img.shape[:2]; m=Image.new('L',(w,h),0); ImageDraw.Draw(m).rounded_rectangle((0,0,w-1,h-1),r,fill=255); a=np.asarray(m,np.float32)[...,None]/255*o; q=x[y0:y0+h,x0:x0+w]; x[y0:y0+h,x0:x0+w]=q*(1-a)+img*a; return x
def bg(): return (NAVY/255*(1.15-.5*((xx-W/2)**2+(yy-H/2)**2)[...,None]/(W*W/4+H*H/4))).astype(np.float32)
_au=None
def wave(x,t,y0,h,win=2.2):
    global _au
    if _au is None:
        from scipy.io import wavfile
        sr,a=wavfile.read(f'{PR}/{KIND}.wav'); _au=(sr,np.abs(a.astype(np.float32)/32767).max(1))
    sr,a=_au; n=W//10; im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    for k in range(n):
        tt=t+(k/n-.5)*win; i=int(tt*sr); j=i+int(win/n*sr); v=a[max(0,i):max(1,j)].max() if j>0 and i<len(a) else 0; v=min(1,v*1.15); hh=max(3,v*h/2); X=k*10+5; c=AMB if tt<=t else (110,130,170); d.rounded_rectangle((X-3,y0-hh,X+3,y0+hh),3,fill=c+(255,))
    d.rectangle((W/2-2,y0-h/2-20,W/2+2,y0+h/2+20),fill=(255,255,255,200)); return over(x,np.asarray(im,np.float32)/255)
_mo=None
def mosaic(u):
    global _mo
    if _mo is None:
        A=np.load(f'{PR}/thumbs.npy'); n=len(A); c=47 if WIDE else 27; r=-(-n//c); B=np.zeros((c*r,68,160,3),np.uint8); B[:n]=A; _mo=Image.fromarray(B.reshape(r,c,68,160,3).transpose(0,2,1,3,4).reshape(r*68,c*160,3))
    M=_mo; full=max(M.width/W,M.height/H); z0=(160*(3.2 if WIDE else 1.6))/W; k=z0*(full/z0)**u; w,h=W*k,H*k; cx,cy=M.width*.52,M.height*.46; cx=cx+(M.width/2-cx)*u; cy=cy+(M.height/2-cy)*u; x0=min(max(0,cx-w/2),max(0,M.width-w)); y0=min(max(0,cy-h/2),max(0,M.height-h)); 
    return np.asarray(M.resize((W,H),Image.BOX if k>1.5 else Image.BICUBIC,box=(x0,y0,min(M.width,x0+w),min(M.height,y0+h))),np.float32)/255
STG=[('wire','뼈대'),('clay','모양'),('color','재질'),('lit','빛'),('snow','멈춘 눈송이 11,000개')]
def build(t,t0,D):
    """stages with vertical wipe; global frame runs 24..166 in half frames"""
    u=min(1,max(0,(t-t0)/D)); B=[24,54,78,102,126,166]; T=[0,.19,.38,.57,.76,1]; k2=np.interp(u,T,B); i=min(4,max(j for j in range(5) if u>=T[j])); x=mk(STG[i][0],int(k2)); wd=.30/D
    if i>0 and u<T[i]+wd:
        w=sm(0,1,(u-T[i])/wd); p=mk(STG[i-1][0],int(k2)); X=int(W*w) if WIDE else int(H*w); y=p.copy()
        if WIDE: y[:,:X]=x[:,:X]; y[:,max(0,X-3):X+3]=1
        else: y[:X]=x[:X]; y[max(0,X-3):X+3]=1
        x=y
    return x,i,t0+D*T[i],t0+D*(T[i+1] if i<4 else 1.01)
def poster(w,h): return np.asarray(cover(Image.open(R+'/images/thumbnail.jpg').convert('RGB'),w,h),np.float32)/255
def play(x,cx,cy,r):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=(8,14,30,200)); d.polygon([(cx-r*.32,cy-r*.48),(cx-r*.32,cy+r*.48),(cx+r*.52,cy)],fill=(255,255,255,255)); return over(x,np.asarray(im,np.float32)/255)
def f12(t,a,rate=12): return int((t-a)*rate+1e-6)
def sound(x,t,a,b,name,shot,i0,no=None):
    if WIDE:
        w,h=940,400; x=card(x,film(shot,i0+f12(t,a),None,w,h),(W-w)//2,96,sm(a,a+.15,t)); x=wave(x,t,690,230); return over(x,txt(((name,EB,70,WHT),),850),sm(a,a+.2,t))
    w,h=960,540; x=card(x,film(shot,i0+f12(t,a),None,w,h),60,640,sm(a,a+.15,t)); x=wave(x,t,1400,260); return over(x,txt(((name,EB,86,AMB),),1210),sm(a,a+.2,t))
def f_wide(t):
    if t<8:
        x=band('L1',f12(t,0,11)); x=cap(x,t,.5,3.9,'이 장면에는 사진도, 촬영도 없습니다'); x=cap(x,t,4.1,7.8,'영상을 만들어 주는 AI도 쓰지 않았습니다')
    elif t<16:
        x=bg(); n=int((t-8.2)/4.6*sum(map(len,CODE))); x=over(x,codepanel(CODE,min(n,10**6),(60,60,1190,900),36)); 
        if t>12.2: w,h=660,371; x=card(x,cv2_(mk('snow',int(120+(t-12.2)*11)),w,h),1220,290,sm(12.2,12.7,t))
        x=cap(x,t,8.3,11.9,'그 대신, AI(Claude)가 코드를 썼습니다'); x=cap(x,t,12.1,15.8,('이 코드가 이 장면이 됩니다. 전부 1,580줄',WHT))
    elif t<19.5: x=early('c0'); x=cap(x,t,16.1,19.4,'처음 나온 그림은 회색 공 여섯 개였습니다')
    elif t<24: x=early(('w1','w2','w4','w5','w3')[min(4,int((t-19.5)/.9))]); x=cap(x,t,19.6,23.9,'눈 내리는 산골 역을 짓고')
    elif t<28: x=early(('p0004','p0003','p0001','p0002')[min(3,int(t-24))]); x=cap(x,t,24.1,27.9,'인형을 하나씩 세웠습니다')
    elif t<44:
        if t<41: 
            x,i,a,b=build(t,28,13); x=lab(x,t,a+(.1 if i else 0),b,i+1,STG[i][1])
        else: x=band('L1',int((t-41)*12)+40); x=cap(x,t,41.2,43.9,'이렇게 한 장면이 완성됩니다')
    elif t<54:
        i=f12(t,44)%78; i=i if i<40 else 78-i; x=mk('puppet',i*2).copy(); x=lab(x,t,44.1,53.9,'▶','움직임은 1초에 12장'); x=cap(x,t,44.3,48.9,'손으로 옮겨 찍은 인형극처럼'); x=cap(x,t,49.1,53.8,'일부러 뚝뚝 끊어 움직였습니다')
    elif t<64:
        if t<57.2: x=mk('tunnel',8+2*f12(t,54)).copy()
        else: x=band('L5',f12(t,57.2)%66)
        x=cap(x,t,54.2,57.1,'멈춘 1초 속을 걸으면'); x=cap(x,t,57.4,63.8,'눈송이가 밀려나 지나온 길이 남습니다')
        if t>58.4: x=over(x,codepanel(CARVE,int((t-58.4)*70),(1180,150,1850,470),25,title='carver()'),sm(58.4,58.8,t))
    elif t<72:
        i=f12(t,64)%66; a=band('L9',i,'raw'); b=band('L9',i); X=int(W*(.12+.80*(.5-.5*np.cos((t-64)/8*2*np.pi*1.0+.3)))); x=b.copy(); x[:,X:]=a[:,X:]; x[132:948,max(0,X-2):X+2]=1
        x=over(x,txt((('색 보정 뒤',BD,40,WHT),),160,90,'l'),sm(60,120,X-160) if X<400 else 1); x=over(x,txt((('그린 그대로',BD,40,WHT),),160,W-90,'r'),sm(0,1,(W-X-300)/80)); x=cap(x,t,64.2,71.8,'마지막으로 색과 필름 입자를 입혔습니다')
    elif t<86:
        x=bg()
        if t<74: x=wave(x,t,600,260); x=over(x,txt((('소리도 녹음하지 않았습니다',EB,76,WHT),('전부 계산해서 만든 파형입니다',EB,76,AMB)),230),sm(72,72.4,t)*(1-sm(73.8,74,t)))
        else:
            for a,b,nm,s,i0 in((74,76.4,'시곗바늘','T9',0),(76.4,78.8,'눈 밟는 소리','P4',0),(78.8,81.2,'호루라기','P7',0),(81.2,83.6,'기차 경적','R7',4),(83.6,86,'오르골','L3',8)):
                if a<=t<b: x=sound(x,t,a,b,nm,s,i0)
    elif t<94:
        x=mosaic(sm(86.2,91.5,t)); x=x*(1-.45*sm(88,90,t)); x=over(x,txt((('그린 그림 2,954장',EB,120,AMB),('모아서 4분 22초',EB,84,WHT)),410),sm(88.4,89.0,t)*(1-sm(93.7,94,t)))
    else:
        x=film('C1',60+f12(t,94),'nt',W,H,.0,.5).copy(); x=x*(1-.62*np.clip((xx/W-.36)/.2,0,1)[...,None]); o=sm(94.3,95,t); w,h=768,432; x=card(x,poster(w,h),1070,250,o); x=play(x,1070+w-90,250+h-90,52) if o>.9 else x
        x=over(x,txt((('본편 「윤초」 4분 22초',EB,62,WHT),('설명란의 링크에서 이어 보세요',BD,40,(200,208,224))),720,1454),sm(95,95.6,t)); x=x*(1-sm(103.2,104,t))
    return x
def cv2_(x,w,h): return np.asarray(Image.fromarray((np.clip(x,0,1)*255).astype(np.uint8)).resize((w,h),Image.LANCZOS),np.float32)/255
def f_tall(t):
    if t<4: x=mk('snow',118+int(t*12)); x=cap(x,t,.0,2.1,'이 장면,',('촬영한 게 아닙니다',AMB)); x=cap(x,t,2.2,3.95,'영상 만드는 AI도','쓰지 않았어요')
    elif t<8: x=bg(); x=over(x,codepanel(CODE,int((t-4.0)/3.0*sum(map(len,CODE))),(40,560,1040,1560),31)); x=cap(x,t,4.05,7.95,'AI(Claude)가 쓴 코드로',('그렸습니다',AMB))
    elif t<10: x=early('c0') if t<9 else early(('w4','p0003')[int((t-9)/.5)]); x=cap(x,t,8.05,9.95,'처음엔',('회색 공이었는데',AMB))
    elif t<20: x,i,a,b=build(t,10,10); x=lab(x,t,a+(.08 if i else 0),b,i+1,STG[i][1] if i<4 else '눈송이 11,000개')
    elif t<24: i=f12(t,20)%78; x=mk('puppet',2*(i if i<40 else 78-i)); x=cap(x,t,20.05,23.95,'인형은 1초에 12장씩',('한 장 한 장 움직이고',AMB))
    elif t<30:
        x=bg(); x=cap(x,t,24.05,29.95,'소리도 녹음 없이',('계산해서 만들었습니다',AMB))
        for a,b,nm,s,i0 in((24,26,'시곗바늘','T9',0),(26,28,'눈 밟는 소리','P4',0),(28,30,'기차 경적','R7',4)):
            if a<=t<b: x=sound(x,t,a,b,nm,s,i0)
    elif t<33.4: x=mosaic(sm(30,32.4,t)); x=x*(1-.5*sm(31,32,t)); x=over(x,txt((('그림 2,954장',EB,124,AMB),('모아서 4분 22초',EB,84,WHT)),760),sm(31.2,31.7,t))
    else: x=endcard(t,33.4,40)
    return x
def endcard(t,a,b):
    x=vert('A2',30+f12(t,a)%6).copy()*.42; w,h=960,540; o=sm(a+.1,a+.5,t); x=card(x,poster(w,h),60,640,o); x=play(x,60+w-110,640+h-110,64) if o>.95 else x
    x=over(x,txt((('본편은 유튜브에 있습니다',EB,80,WHT),),430),o); x=over(x,txt((('「윤초」 4분 22초',EB,96,AMB),('유튜브 Red piggy',EB,70,WHT)),1240),sm(a+.4,a+.8,t)); return x*(1-sm(b-.5,b,t))
def f_teaser(t):
    C=[(0,2.2,'T13',0),(2.2,6.2,'L1',12),(6.2,9.6,'P8',14),(9.6,12.0,'A2',7),(12.0,15.0,'L5',18),(15.0,18.2,'L9',11),(18.2,20.4,'L13',7)]
    for a,b,n,i0 in C:
        if a<=t<b: x=vert(n,i0+f12(t,a)); break
    else: x=np.zeros((H,W,3),np.float32)+.012 if t<20.9 else endcard(t,20.9,24)
    x=cap(x,t,.0,2.15,'오늘 밤 자정,',('1초가 더해진다',AMB)); x=cap(x,t,2.5,6.1,'온 세상이 멈추고',('한 사람만 움직인다',AMB)); x=cap(x,t,6.4,9.5,'40년 전 그는, 1초 때문에',('이 사람을 두고 갔다',AMB)); x=cap(x,t,12.2,17.9,'이번에는',('1초 늦기로 했다',AMB)); return x
DURS={'wide':104,'tall':40,'teaser':24}; FN={'wide':f_wide,'tall':f_tall,'teaser':f_teaser}[KIND]
def out(k):
    t=k/FPS; x=FN(t); x=x*VIG if WIDE or KIND!='x' else x; g=GR[(k//2*3)%4]; x=x+g*.010; return (np.clip(x,0,1)*255+.5).astype(np.uint8)
def outb(k): return out(k).tobytes()
if __name__=='__main__':
    if sys.argv[2]=='still':
        od=sys.argv[4]; os.makedirs(od,exist_ok=True)
        def s(q): Image.fromarray(out(round(float(q)*FPS))).save(f'{od}/{KIND}_{float(q):06.2f}.png')
        with Pool(4) as P: P.map(s,sys.argv[3].split(','))
        sys.exit()
    N=DURS[KIND]*FPS; o=sys.argv[2]
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',f'{PR}/{KIND}.wav','-c:v','libx264','-preset','medium','-crf','19','-pix_fmt','yuv420p','-profile:v','high','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',o],stdin=subprocess.PIPE)
    with Pool(4) as P:
        for b in P.imap(outb,range(N),chunksize=12): p.stdin.write(b)
    p.stdin.close(); print('done',p.wait(),N/FPS)
