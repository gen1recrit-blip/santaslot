#!/usr/bin/env python3
"""Close look at the parrot's head in every 3rd frame of a raw reaction clip (head found from the clean plate)."""
import cv2, numpy as np, sys
plate=cv2.imread('/home/claude/work/fix/bg2/plate.png')
for path in sys.argv[1:]:
    c=cv2.VideoCapture(path); tiles=[]; i=0
    while True:
        ok,f=c.read()
        if not ok: break
        if f.shape[:2]!=(1080,1920): f=cv2.resize(f,(1920,1080),interpolation=cv2.INTER_AREA)
        if i%3==0:
            d=cv2.absdiff(f,plate).astype(np.int32).sum(2); m=(d>60).astype(np.uint8); m[:, :1100]=0
            m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
            ys,xs=np.where(m>0)
            if len(ys)>500:
                y0=int(np.percentile(ys,1)); 
                band=m[y0:y0+230]; bx=np.where(band>0)[1]; cx=int(np.median(bx)) if len(bx) else 1700
                x0=min(max(cx-150,0),1920-300); y1=min(max(y0-10,0),1080-300)
                t=f[y1:y1+300,x0:x0+300]
            else: t=np.zeros((300,300,3),np.uint8)
            cv2.putText(t,str(i),(6,22),cv2.FONT_HERSHEY_SIMPLEX,.6,(255,255,255),2); tiles.append(cv2.resize(t,(200,200)))
        i+=1
    cols=9; rows=[np.hstack(tiles[k:k+cols]+[np.zeros_like(tiles[0])]*(cols-len(tiles[k:k+cols]))) for k in range(0,len(tiles),cols)]
    out=path.rsplit('.',1)[0]+'_beak.jpg'; cv2.imwrite(out,np.vstack(rows),[cv2.IMWRITE_JPEG_QUALITY,88]); print(out,i,'frames')
