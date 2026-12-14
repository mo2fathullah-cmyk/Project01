"""Re-order the logos on the supplied IConGETech poster (img/poster.webp).
Order: CEGeoGTech, UniMAP | NRCT (centre) | ATIP, WIIPA, TUIASI. No labels.
Output is 2x (1440x2080) so the new logos stay sharp."""
from PIL import Image, ImageDraw
import os
H=os.path.dirname(os.path.abspath(__file__)); R=os.path.join(H,'..','..')
A=lambda f: Image.open(os.path.join(R,'combined3','assets',f)).convert('RGBA')
S=2
im=Image.open(os.path.join(H,'..','img','poster.webp')).convert('RGB').resize((720*S,1040*S),Image.LANCZOS)
d=ImageDraw.Draw(im)

def row(cx,cy,h,gap):
    left=[(A('cegeogtech.png'),1.0),(A('logo-unimap.png'),1.0)]
    mid=(A('nrct.png'),1.18)
    right=[(A('atip.png'),1.06),(A('wiipa.png'),1.0),(A('tuiasi.png'),1.06)]
    sz=lambda im_,k:(round(im_.width*h*k/im_.height),round(h*k))
    lw=sum(sz(*x)[0] for x in left)+gap*(len(left)-1)
    rw=sum(sz(*x)[0] for x in right)+gap*(len(right)-1)
    mw=sz(*mid)[0]
    half=max(lw,rw)+gap+mw/2
    out=[]
    x=cx-mw/2-gap-lw
    for a,k in left: w,hh=sz(a,k);out.append((a,x,w,hh));x+=w+gap
    w,hh=sz(*mid);out.append((mid[0],cx-w/2,w,hh))
    x=cx+mw/2+gap
    for a,k in right: w,hh=sz(a,k);out.append((a,x,w,hh));x+=w+gap
    return half,out

def paste(out,cy):
    for a,x,w,hh in out:
        r=a.resize((w,hh),Image.LANCZOS); im.paste(r,(round(x),round(cy-hh/2)),r)

# top: white plate centred on the poster, NRCT at x=720
cx,cy=720*1,81*S
half,out=row(cx,cy,74,34)
pad=30
d.rounded_rectangle((cx-half-pad,cy-78,cx+half+pad,cy+78),radius=22,fill='white')
paste(out,cy)

# footer: repaint the white band left of the diagonal and centre the row in it
d.rectangle((0,971*S,398*S,1040*S),fill='white')
half,out=row(199*S,1006*S,52,20)
paste(out,1006*S)
print('top plate',cx-half-pad,cx+half+pad,'footer row',199*S-half,199*S+half)
im.save(os.path.join(H,'IConGETech2027-poster.png'))
im.save(os.path.join(H,'IConGETech2027-poster-whatsapp.jpg'),quality=90)
