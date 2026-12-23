"""Turn a word into an 'inflated' height field: solving laplace(u) = -1 inside the
letter outline gives the same swell a pressurised membrane has."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi, sparse
from scipy.sparse.linalg import spsolve
RES = 0.016
W, H = 11.4, 4.8
NX, NY = int(W/RES), int(H/RES)

def mask(text, font, width, track=0.0, ystretch=1.0):
    f = ImageFont.truetype(font, 600)
    x = 0; im = Image.new('L', (6000, 1200), 0); d = ImageDraw.Draw(im)
    for c in text:
        d.text((200+x, 100), c, font=f, fill=255); x += f.getlength(c)+track*600
    im = im.crop(im.getbbox())
    w = int(width/RES); h = int(w*im.height/im.width*ystretch)
    im = im.resize((w, h), Image.LANCZOS)
    out = Image.new('L', (NX, NY), 0); out.paste(im, ((NX-w)//2, (NY-h)//2))
    a = np.asarray(out, float)[::-1]/255
    return ndi.gaussian_filter(a, 1.5) > .5

def inflate(m, soft=2.0):
    idx = -np.ones(m.shape, int); n = m.sum(); idx[m] = np.arange(n)
    ys, xs = np.nonzero(m); rows, cols = [], []
    for dy, dx in ((0,1),(0,-1),(1,0),(-1,0)):
        j = idx[ys+dy, xs+dx]; k = j >= 0
        rows.append(np.arange(n)[k]); cols.append(j[k])
    r = np.concatenate(rows); c = np.concatenate(cols)
    A = sparse.csc_matrix((np.r_[np.full(n,4.), -np.ones(len(r))], (np.r_[np.arange(n), r], np.r_[np.arange(n), c])), shape=(n,n))
    u = spsolve(A, np.full(n, RES*RES))
    phi = np.zeros(m.shape); phi[m] = 2*u
    d = ndi.distance_transform_edt(~m)*RES
    phi -= .55*d + .3*d*d
    return ndi.gaussian_filter(phi, soft)

if __name__ == '__main__':
    F='fonts/BagelFatOne.ttf'
    a = mask('404', F, 8.3, .03); b = mask('VARDAN', F, 9.7, .02, 1.12)
    blob = ndi.gaussian_filter((a|b).astype(float), 26) > .42
    np.savez('fields.npz', a=inflate(a), b=inflate(b), m=np.minimum(inflate(blob, 14), .9))
    for k,v in np.load('fields.npz').items(): print(k, v.shape, v.max())
