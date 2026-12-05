import cv2, numpy as np, sys
from PIL import Image
def cut(path, rects, out, iters=8, white_above=None):
    im=cv2.imread(path); h,w=im.shape[:2]
    full=np.zeros((h,w),np.uint8)
    for r in rects:
        (x0,y0,x1,y1)=r[:4]; wa=r[4] if len(r)>4 else None
        mask=np.full((h,w),cv2.GC_BGD,np.uint8); mask[y0:y1,x0:x1]=cv2.GC_PR_FGD
        bg=np.zeros((1,65)); fg=np.zeros((1,65))
        if wa:
            hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV)
            wh=(hsv[...,2]>185)&(hsv[...,1]<30)
            wh[wa:,:]=False
            mask[wh & (mask==cv2.GC_PR_FGD)]=cv2.GC_BGD
        cv2.grabCut(im,mask,None,bg,fg,iters,cv2.GC_INIT_WITH_MASK)
        m=np.where((mask==1)|(mask==3),255,0).astype(np.uint8)
        n,lab,st,_=cv2.connectedComponentsWithStats(m)
        if n>1:
            i=1+np.argmax(st[1:,4]); m=np.where(lab==i,255,0).astype(np.uint8)
        # fill holes
        ff=m.copy(); cv2.floodFill(ff,None,(0,0),255); m=m|cv2.bitwise_not(ff)
        full=np.maximum(full,m)
    full=cv2.GaussianBlur(full,(0,0),1.0)
    ys,xs=np.where(full>10); x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max()
    rgba=np.dstack([cv2.cvtColor(im,cv2.COLOR_BGR2RGB),full])[y0-6:y1+6,x0-6:x1+6]
    Image.fromarray(rgba,'RGBA').save(out)
    return out
if __name__=='__main__':
    cut('trio-standing.jpg',[(165,420,420,1270,760),(425,420,662,1270),(660,420,905,1270)],'/tmp/trio2.png')
