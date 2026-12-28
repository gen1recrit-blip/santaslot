import cv2,numpy as np,sys
# sheet2.py out height files...  : side by side at one height
out,h=sys.argv[1],int(sys.argv[2]); L=[]
for f in sys.argv[3:]:
    i=cv2.imread(f)
    if i is not None: L.append(cv2.copyMakeBorder(cv2.resize(i,(int(i.shape[1]*h/i.shape[0]),h),interpolation=cv2.INTER_AREA if i.shape[0]>h else cv2.INTER_CUBIC),2,2,2,2,cv2.BORDER_CONSTANT,value=(0,0,255)))
rows=[]; cur=[]; w=0
for i in L:
    if w+i.shape[1]>2300 and cur: rows.append(np.hstack(cur)); cur=[]; w=0
    cur.append(i); w+=i.shape[1]
rows.append(np.hstack(cur)); W=max(r.shape[1] for r in rows); cv2.imwrite(out,np.vstack([cv2.copyMakeBorder(r,0,0,0,W-r.shape[1],cv2.BORDER_CONSTANT) for r in rows]),[1,88])
