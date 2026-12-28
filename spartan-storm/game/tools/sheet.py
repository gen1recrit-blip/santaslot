"""python3 sheet.py <out.jpg> <columns> <width of one> files...   lays pictures side by side with their names"""
import cv2,sys,numpy as np,os
out,cols,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); L=[]
for f in sys.argv[4:]:
    im=cv2.imread(f)
    if im is None: continue
    q=cv2.resize(im,(w,int(im.shape[0]*w/im.shape[1])),interpolation=cv2.INTER_AREA); cv2.putText(q,os.path.basename(f)[:-4].split('_',1)[-1],(8,24),0,.7,(0,0,0),4,cv2.LINE_AA); cv2.putText(q,os.path.basename(f)[:-4].split('_',1)[-1],(8,24),0,.7,(255,255,255),2,cv2.LINE_AA); L.append(q)
h=max(q.shape[0] for q in L); L=[np.vstack([q,np.zeros((h-q.shape[0],w,3),np.uint8)]) for q in L]; L+=[np.zeros_like(L[0])]*(-len(L)%cols); cv2.imwrite(out,np.vstack([np.hstack(L[i:i+cols]) for i in range(0,len(L),cols)]))
