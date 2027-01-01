import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'film'))
import numpy as np,os
from PIL import Image
from multiprocessing import Pool
from edl import *
S=BUILD+'/frames'
L=[(n,i) for n,d,p in EDL if os.path.isdir(f'{S}/{n}') for i in range(round(d*12)) if os.path.exists(f'{S}/{n}/{i:04d}.png')]
def f(a):
    im=Image.open(f'{S}/{a[0]}/{a[1]:04d}.png').convert('RGB'); c=Image.new('RGB',(160,68)); w=round(68*im.width/im.height); im=im.resize((w,68),Image.BOX); c.paste(im,((160-w)//2,0)); x=np.asarray(c,np.float32)/255
    if PAST[a[0]]: l=x.mean(-1,keepdims=True); x=(l+(x-l)*.5)*np.array([1.07,1,.89])
    return (np.clip(.01+1.25*x**.82,0,1)*255).astype(np.uint8)
if __name__=='__main__':
    with Pool(4) as P: A=np.stack(P.map(f,L,chunksize=40))
    np.save(BUILD+'/promo/thumbs.npy',A); print(A.shape,len(L))
