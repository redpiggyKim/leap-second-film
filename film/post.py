"""grade + titles + assemble. usage: post.py framesdir out.mp4 [audio] [preview]"""
import sys,os,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from multiprocessing import Pool
from edl import *
src,out=sys.argv[1],sys.argv[2]; aud=sys.argv[3] if len(sys.argv)>3 and sys.argv[3]!='-' else None; prev=len(sys.argv)>4
W,H=(960,408) if prev else (1920,816); FPS=12
F='/usr/share/fonts/truetype/nanum/'; MJ=F+'NanumMyeongjo.ttf'; MJB=F+'NanumMyeongjoExtraBold.ttf'; JP='/usr/share/fonts/opentype/ipafont-gothic/ipagp.ttf'
def fo(p,s): return ImageFont.truetype(p,round(s*H/816))
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); vig=1-.34*np.clip((((xx-W/2)/(W/2))**2*.8+((yy-H/2)/(H/2))**2*.55),0,2)**1.5; vig=vig[...,None]
PW=round(640/476*H/2)*2; px0=(W-PW)//2
xp=(xx-px0)/PW*2-1; vp=(1-.42*np.clip(xp**2*.8+((yy-H/2)/(H/2))**2*.7,0,2)**1.4)[...,None]
edge=np.clip(np.minimum(xx-px0,px0+PW-xx)/3,0,1)[...,None]*np.clip(np.minimum(yy,H-yy)/3+.0,0,1)[...,None]
GR=[np.random.RandomState(k).normal(size=(H,W)).astype(np.float32) for k in range(6)]
def curve(x,lift,gain,gam): return lift+gain*np.clip(x,0,2)**gam
def soft(x): return np.where(x>.7,.7+.3*np.tanh((x-.7)/.3*.85),x)
def text_layer(items):
    im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im)
    for s,f,y,sp in items:
        if sp: 
            ws=[d.textlength(c,font=f) for c in s]; tot=sum(ws)+sp*(len(s)-1); x=(W-tot)/2
            for c,w in zip(s,ws): d.text((x,y),c,font=f,fill=255,anchor='lm'); x+=w+sp
        else: d.text((W/2,y),s,font=f,fill=255,anchor='mm')
    return np.asarray(im,np.float32)[...,None]/255
k=H/816
TL={'P2':text_layer([('40년 전, 12월 31일',fo(MJB,34),H*.87,0)]),'T1':text_layer([('오늘, 12월 31일',fo(MJB,34),H*.875,0)]),
 'TITLE1':text_layer([('윤초',fo(MJB,150),H*.42,46*k)]),'TITLE2':text_layer([('LEAP SECOND',fo(MJ,27),H*.615,9*k)]),'TITLE3':text_layer([('시계와 지구의 시간을 맞추려고 덤으로 끼워 넣는 1초',fo(MJ,30),H*.715,0)]),
 'A6':text_layer([('그 역의 시계는 지금도',fo(MJB,42),H*.135,0),('1초 늦다.',fo(MJB,42),H*.22,0)]),'END':text_layer([('윤초',fo(MJB,92),H*.5,30*k)])}
NG=F+'NanumMyeongjoBold.ttf'
def card(items,cx=.735):
    im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im); h=sum(q[3] for q in items); y=H*.5-h*H/816/2
    for s,f,lv,ad in items:
        if s: d.text((W*cx,y+ad*k/2),s,font=f,fill=int(255*lv),anchor='mm')
        y+=ad*k
    return np.asarray(im,np.float32)[...,None]/255
def rl(ko,en): return [(ko,fo(MJB,30),.88,38),(en,fo(NG,24),.74,62)]
def nm(ko,en=None): return [(ko,fo(MJB,52),1,62)]+([(en,fo(NG,32),.9,44)] if en else [])
G_=('',None,0,34)
CR=[(1.8,6.2,rl('제작','Produced by')+nm('김규훈','Kim Gunhun')),
 (6.6,11.0,rl('각본 · 연출','Written and Directed by')+nm('Claude (Anthropic)')),
 (11.4,16.4,rl('인형 · 세트 · 애니메이션 · 촬영 · 편집','Puppets, Sets, Animation, Camera, Editing')+nm('Claude')+[G_]+rl('음악 · 음향','Original Score and Sound')+nm('Claude')),
 (16.8,21.4,rl('등장인물','Characters')+[('',None,0,14)]+[x for a_,b_ in(('늙은 역장','The Old Stationmaster'),('젊은 역장','The Young Stationmaster'),('어머니','The Mother'),('소녀','The Girl')) for x in((a_,fo(MJB,34),1,42),(b_,fo(NG,24),.8,54))]),
 (21.8,26.0,rl('제작 도구','Made with')+[('Blender · Python · FFmpeg',fo(MJB,36),1,56),G_]+rl('글꼴','Typefaces')+[('나눔명조 · 나눔스퀘어',fo(MJB,36),1,48),('Nanum Myeongjo · Nanum Square',fo(NG,24),.8,40)]),
 (26.4,32.2,[('이 영화의 모든 그림과 소리는',fo(MJB,32),1,42),('AI가 코드로 만들었습니다.',fo(MJB,32),1,42),('Every image and sound was made by AI, in code.',fo(NG,24),.8,38),('',None,0,34),('실제 인물의 얼굴과 목소리,',fo(MJB,28),1,38),('기존 영상과 음악은 쓰지 않았습니다.',fo(MJB,28),1,40),('No real faces, voices, footage or existing music.',fo(NG,24),.8,38),('',None,0,34),('달재역은 실제로 없는 역입니다.',fo(MJB,28),1,40),('Daljae Station does not exist.',fo(NG,24),.8,36)]),
 (32.6,36.7,[('윤초',fo(MJB,86),1,112),('LEAP SECOND',fo(NG,28),.85,60),('2026  대한민국',fo(MJB,27),.95,40),('Republic of Korea',fo(NG,24),.8,34)])]
CR=[(a_,b_,card(c_)) for a_,b_,c_ in CR]
shade=1-.62*np.clip((xx/W-.40)/.30,0,1)[...,None]
ENL={'P2':text_layer([('Forty years ago, December 31',fo(NG,27),H*.927,0)]),'T1':text_layer([('Today, December 31',fo(NG,27),H*.932,0)]),
 'TITLE':text_layer([('The one extra second added to keep our clocks in step with the Earth',fo(NG,27),H*.775,0)]),
 'A6':text_layer([("To this day, the station clock runs one second slow.",fo(NG,28),H*.295,0)]),
 'T2':card([('NOTICE',fo(NG,34),1,62),('At midnight tonight,',fo(NG,30),1,42),('one second',fo(NG,30),1,42),('will be added.',fo(NG,30),1,60),('23 : 59 : 60',fo(NG,32),1,62),('Railway Bureau',fo(NG,25),.85,34)],.902)}
SH2=1-.60*np.clip((xx/W-.765)/.05,0,1)[...,None]
def sm(a,b,x): x=min(1,max(0,(x-a)/(b-a))); return x*x*(3-2*x)
FADES={'P1':(1.2,0),'P10':(0,1.2),'T1':(1.4,0),'R8':(0,.9),'A1':(.8,0),'A4':(0,1.2),'A5':(1.6,0),'A6':(0,1.2),'C1':(1.6,1.3)}
def frame(a,fest=False):
    n,i=a; t=i/FPS; past=PAST[n]; d=DUR[n]; g=GR[(i*5+len(n))%6]; g=np.roll(g,((i*37)%H,(i*91)%W),(0,1))[...,None]; txt=None
    if n.startswith('BLK') or n in('TITLE','END'):
        x=np.zeros((H,W,3),np.float32)+.012
        if n=='TITLE':
            o=1-sm(4.3,5.2,t); x+=(TL['TITLE1']*sm(.2,1.1,t)+TL['TITLE2']*.62*sm(.9,1.7,t)+TL['TITLE3']*.72*sm(1.5,2.3,t))*o*np.array([.95,.90,.80],np.float32)
        if n=='TITLE' and fest: x+=ENL['TITLE']*.72*sm(1.5,2.3,t)*o*np.array([.95,.90,.80],np.float32)
        if n=='END': x+=TL['END']*sm(1.0,1.12,t)*(1-sm(5.2,6.6,t))*np.array([.95,.90,.80],np.float32)
        x+=g*.010
    else:
        p=f'{src}/{n}/{i:04d}.png'
        if not os.path.exists(p):
            L=sorted(f for f in os.listdir(f'{src}/{n}')); b=[f for f in L if f<=f'{i:04d}.png']; p=f'{src}/{n}/{(b or L)[-1 if b else 0]}'
        im=Image.open(p).convert('RGB'); w=PW if past else W; im=im.resize((w,H),Image.LANCZOS)
        if not prev: im=im.filter(ImageFilter.UnsharpMask(1.6,55,2))
        x=np.asarray(im,np.float32)/255
        # bloom
        sml=im.resize((w//8,H//8),Image.BILINEAR); b=np.clip(np.asarray(sml,np.float32)/255-.62,0,1); b=Image.fromarray((np.clip(b*2,0,1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5*k)).resize((w,H),Image.BICUBIC); x=x+np.asarray(b,np.float32)/255*.28
        dawn=n in('A5','A6'); fz=n[0]=='L' and n!='L8' or (n=='T13' and t>=1.1)
        if past:
            l=(x@np.array([.3,.59,.11],np.float32))[...,None]; r=np.clip((x[...,:1]-np.maximum(x[...,1:2],x[...,2:3])*1.0-.18)*4,0,1); s=.42+.58*r; x=l+(x-l)*s; x=x*np.array([1.07,1.0,.89],np.float32); x=curve(x,.022,1.22,.86)
            X=np.zeros((H,W,3),np.float32)+.006; X[:,px0:px0+PW]=x; x=X*vp*edge+(1-edge)*.006
        else:
            x=curve(x,.012,1.10 if dawn else 1.20,.96 if dawn else .84)
            if fz: x=x*np.array([.95,1.01,1.07],np.float32)
            elif not dawn: x=x*np.array([1.03,1.0,.985],np.float32)
            l=(x@np.array([.3,.59,.11],np.float32))[...,None]; x=l+(x-l)*(1.0 if dawn else 1.06); x=x*vig
        fl=1+.012*np.sin(i*2.1+len(n))*(1 if not fz else .3); x=x*fl
        x=soft(x)+g*(.020 if past else .013)*(.4+.6*np.sqrt(np.clip(x.mean(-1,keepdims=True),0,1)))
        fi,fo_=FADES.get(n,(0,0)); m=1
        if fi: m*=sm(0,fi,t+.04)
        if fo_: m*=1-sm(d-fo_,d-.04,t)
        if n=='C1':
            x=x*shade
            for a_,b_,L_ in CR:
                o=sm(a_,a_+.6,t)*(1-sm(b_-.5,b_,t))
                if o>0: x=x*(1-L_*o)+L_*o*np.array([.96,.92,.84],np.float32)
        x=x*m
        if n in('P2','T1'): o=sm(.5 if n=='P2' else 1.2,1.4 if n=='P2' else 2.1,t)*(1-sm(d-1.2,d-.4,t)); a=TL[n]+(ENL[n]*.9 if fest else 0); x=x+a*o*.93*(1-x)
        if n=='T2' and fest: o=sm(.3,.8,t)*(1-sm(d-.3,d,t)); a=ENL[n]*o; x=x*(1-(1-SH2)*o); x=x*(1-a)+a*.96
        if n=='A6': o=sm(1.8,3.0,t)*m; a=(TL[n]+(ENL[n] if fest else 0))*o; x=x*(1-a)+a*np.array([.20,.17,.25],np.float32)
    return (np.clip(x,0,1)*255+.5).astype(np.uint8).tobytes()
def both(a):
    b=frame(a); return b,(frame(a,True) if a[0] in ENL else None)
if __name__=='__main__':
    J=[(n,i) for n,d,p in EDL for i in range(round(d*FPS))]
    if os.environ.get('ONLY'):
        for q in os.environ['ONLY'].split(','):
            n,i=q.split(':'); Image.frombytes('RGB',(W,H),frame((n,int(i)),bool(os.environ.get('FEST')))).save(f'{out}/{n}_{int(i):04d}.png')
        sys.exit()
    def pipe(o,x):
        return subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',aud,'-r','24','-c:v','libx264','-preset','medium','-crf','18','-maxrate','14M','-bufsize','28M','-pix_fmt','yuv420p','-profile:v','high','-level','4.1','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart',o],stdin=subprocess.PIPE)
    A=pipe(out+'/youtube.mp4',0); B=pipe(out+'/festival.mp4',1)
    with Pool(3) as P:
        for a,b in P.imap(both,J,chunksize=6): A.stdin.write(a); B.stdin.write(b or a)
    A.stdin.close(); B.stdin.close(); print('done',A.wait(),B.wait(),len(J)/FPS)
