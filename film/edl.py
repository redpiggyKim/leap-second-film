import re,os
BUILD=os.environ.get('LEAP_BUILD') or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'build'); os.makedirs(BUILD,exist_ok=True)   # frames, sound and films go here
_s=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'shots.py')).read()
D=[(a,float(b),bool(c)) for a,b,c in re.findall(r"@shot\('(\w+)',([\d.]+)(,1)?\)",_s)]
C1=[x for x in D if x[0]=='C1']; D=[x for x in D if x[0]!='C1']
EDL=[('BLK0',2.0,False)]
for a,b,c in D:
    EDL.append((a,b,c))
    if a=='P10': EDL+= [('BLK1',1.0,False),('TITLE',5.5,False)]
    if a=='A4': EDL.append(('BLK2',.8,False))
EDL.append(('END',7.0,False)); EDL+=C1
AT={};t=0
for a,b,c in EDL: AT[a]=t; t+=b
TOTAL=t; DUR={a:b for a,b,c in EDL}; PAST={a:c for a,b,c in EDL}
if __name__=='__main__':
    print(TOTAL); print(' '.join(f'{a}@{v:.1f}' for a,v in AT.items()))
