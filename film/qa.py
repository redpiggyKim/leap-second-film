import sys,os,numpy as np
from PIL import Image
from edl import *
s=BUILD+'/frames'; miss=0
for n,d,p in EDL:
    if not os.path.isdir(f'{s}/{n}'): continue
    a=[]
    for i in range(round(d*12)):
        f=f'{s}/{n}/{i:04d}.png'
        if not os.path.exists(f): miss+=1; a.append(None); continue
        a.append(np.asarray(Image.open(f).convert('L').resize((112,48),Image.BOX),np.float32))
    dl=[(abs(x-y).mean(),i+1) for i,(x,y) in enumerate(zip(a,a[1:])) if x is not None and y is not None]
    if dl:
        m=np.median([q[0] for q in dl]); out=[f'{i}:{v:.1f}' for v,i in dl if v>max(4*m,2.5)]
        dark=[i for i,x in enumerate(a) if x is not None and x.mean()<6]
        if out or dark: print(n,'med',round(float(m),2),'jumps',out[:8],'dark',dark[:5])
print('missing',miss)
