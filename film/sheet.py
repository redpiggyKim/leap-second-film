import sys,os,glob
from PIL import Image,ImageDraw
d,names,out,cols=sys.argv[1],sys.argv[2].split(','),sys.argv[3],int(sys.argv[4]); mx=int(sys.argv[5]) if len(sys.argv)>5 else 4
W=480;im=[]
for n in names:
    f=sorted(glob.glob(f'{d}/{n}/*.png')); k=min(mx,len(f)); f=[f[round(i*(len(f)-1)/max(1,k-1))] for i in range(k)] if k else []
    for p in f:
        a=Image.open(p).convert('RGB'); a=a.resize((round(a.width*204/a.height),204)); c=Image.new('RGB',(W,204)); c.paste(a,((W-a.width)//2,0)); ImageDraw.Draw(c).text((4,2),n+' '+os.path.basename(p)[:4],fill=(255,255,0)); im.append(c)
r=-(-len(im)//cols); S=Image.new('RGB',(W*cols,204*r))
for i,c in enumerate(im): S.paste(c,(i%cols*W,i//cols*204))
S.save(out)
