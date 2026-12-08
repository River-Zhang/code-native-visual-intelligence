XX, YY = np.meshgrid(np.arange(W, dtype=np.float32),
                     np.arange(H, dtype=np.float32))
im0 = input_rgb0.astype(np.float32)
im1 = input_rgb1.astype(np.float32)

def box_sum(a, r):
    z = np.pad(a, ((1, 0), (1, 0)) + ((0, 0),) * (a.ndim - 2))
    z = np.cumsum(np.cumsum(z, axis=0), axis=1)
    yy = np.arange(a.shape[0])
    xx = np.arange(a.shape[1])
    y0 = np.maximum(yy-r, 0)
    x0 = np.maximum(xx-r, 0)
    y1 = np.minimum(yy+r+1, a.shape[0])
    x1 = np.minimum(xx+r+1, a.shape[1])
    return (z[y1[:, None], x1] - z[y0[:, None], x1]
            - z[y1[:, None], x0] + z[y0[:, None], x0])

def signed_outline(points):
    x = XX * (512.0 / W)
    y = YY * (218.0 / H)
    inside = np.zeros((H, W), dtype=bool)
    d2 = np.full((H, W), 1.e9, dtype=np.float32)
    for i in range(len(points)):
        ax, ay = points[i-1]
        bx, by = points[i]
        dx, dy = bx-ax, by-ay
        if abs(dy) > 1.e-8:
            inside ^= ((ay > y) != (by > y)) & (x < ax+(y-ay)*dx/dy)
        t = np.clip(((x-ax)*dx+(y-ay)*dy)/max(dx*dx+dy*dy, 1.e-8), 0, 1)
        d2 = np.minimum(d2, (x-ax-t*dx)**2 + (y-ay-t*dy)**2)
    return np.sqrt(d2) * np.where(inside, 1., -1.)

person = [
    (-24,207), (0,187), (10,179), (24,172), (41,167), (58,162),
    (75,163), (70,152), (66,139), (64,123), (60,116), (59,107),
    (55,106), (57,99), (54,86), (55,73), (59,59), (65,45),
    (72,34), (80,26), (91,21), (106,15), (122,12), (144,11),
    (156,14), (168,18), (180,25), (189,34), (197,47), (202,57),
    (203,67), (201,82), (200,96), (198,110), (194,123), (196,140),
    (197,165), (192,161), (186,154), (184,164), (181,167), (191,173),
    (200,182), (205,193), (212,207), (220,218), (235,240), (-24,240)
]
bar = [
    (487,-22), (474,0), (468,13), (459,30), (450,45), (431,64),
    (422,80), (415,98), (407,112), (395,127), (381,141), (362,154),
    (358,168), (345,183), (334,193), (317,204), (310,213), (291,240),
    (346,240), (371,218), (387,203), (402,188), (417,174), (431,159),
    (445,145), (459,130), (473,114), (487,98), (500,81), (512,65),
    (532,38), (547,7), (554,-22)
]

def segment(im, next_frame):
    if next_frame:
        a = [(x+13.4+0.010*y, y-4.3+0.023*y) for x,y in person]
        b = [(x+18.1-0.007*y, y-2.8) for x,y in bar]
    else:
        a, b = person, bar
    da = signed_outline(a)
    db = signed_outline(b)
    m = ((da < -7.5) & (db < -7.5)).astype(np.float64)
    x = XX.astype(np.float64)
    y = YY.astype(np.float64)
    r = max(11, int(round(22*W/512)))
    n = np.maximum(box_sum(m, r), 1.)
    mx = box_sum(m*x, r)/n
    my = box_sum(m*y, r)/n
    sxx = np.maximum(box_sum(m*x*x, r)/n-mx*mx, 0.)+2.8
    syy = np.maximum(box_sum(m*y*y, r)/n-my*my, 0.)+2.8
    sxy = box_sum(m*x*y, r)/n-mx*my
    z = im*m[:, :, None]
    av = box_sum(z, r)/n[:, :, None]
    zx = box_sum(z*x[:, :, None], r)/n[:, :, None]-mx[:, :, None]*av
    zy = box_sum(z*y[:, :, None], r)/n[:, :, None]-my[:, :, None]*av
    den = np.maximum(sxx*syy-sxy*sxy, 1.)
    px = (zx*syy[:, :, None]-zy*sxy[:, :, None])/den[:, :, None]
    py = (zy*sxx[:, :, None]-zx*sxy[:, :, None])/den[:, :, None]
    sky = np.clip(av + (x-mx)[:, :, None]*px+(y-my)[:, :, None]*py, 0, 255)
    delta = im-sky
    diff = np.sqrt(.25*delta[:,:,0]**2+.53*delta[:,:,1]**2+.22*delta[:,:,2]**2)

    def extract(d, threshold, reach):
        th = threshold + .70*np.maximum(-d, 0.)-.67*np.maximum(d, 0.)
        score = diff-th
        fg = (d > 9.0) | ((d > -reach) & (score > 0.))
        near = box_sum(fg.astype(np.int32), 1)
        change = (np.abs(score) < 6.) & (d > -reach) & (d < 9.0)
        return np.where(change & ((near <= 2) | (near >= 7)), near >= 7, fg)

    fg1 = extract(da, 12.7, 12.0)
    fg2 = extract(db, 15.0, 15.0)
    return np.where(fg2, 2, np.where(fg1, 1, 0)).astype(np.int32)

lab0 = segment(im0, False)
lab1 = segment(im1, True)

def purity(labels, r):
    n = box_sum(np.ones((H,W), dtype=np.int32), r)
    p = np.zeros((H,W), dtype=np.float32)
    for k in range(3):
        m = labels == k
        p[m] = box_sum(m.astype(np.int32), r)[m]/n[m]
    return p

p0 = purity(lab0, 2)
p1 = purity(lab1, 2)

def gaussian(a, sigma):
    r = max(1, int(math.ceil(2.9*sigma)))
    k = np.exp(-.5*(np.arange(-r,r+1)/sigma)**2)
    k = (k/np.sum(k)).astype(np.float32)
    tail = ((0,0),)*(a.ndim-2)
    ap = np.pad(a, ((0,0),(r,r))+tail, mode="edge")
    b = np.zeros_like(a)
    for i in range(2*r+1):
        b += k[i]*ap[:,i:i+a.shape[1]]
    bp = np.pad(b, ((r,r),(0,0))+tail, mode="edge")
    b.fill(0)
    for i in range(2*r+1):
        b += k[i]*bp[i:i+a.shape[0]]
    return b

def luma(im):
    return .25*im[:,:,0]+.55*im[:,:,1]+.20*im[:,:,2]

low0 = gaussian(luma(im0), 3.9)
low1 = gaussian(luma(im1), 3.9)

def features(im, low, sigma):
    sm = gaussian(im, sigma)
    ll = luma(sm)
    return np.stack((.89*ll, .48*(sm[:,:,0]-sm[:,:,1]),
                     .42*(sm[:,:,2]-sm[:,:,1]), .92*(ll-low)), axis=2)

co0 = features(im0, low0, 1.42)
co1 = features(im1, low1, 1.42)
mi0 = features(im0, low0, .93)
mi1 = features(im1, low1, .93)
fi0 = features(im0, low0, .64)
fi1 = features(im1, low1, .64)

defaults = np.array([[10.,-2.],[14.,-3.],[17.,-3.]], dtype=np.float64)
defaults[:,0] *= W/512.
defaults[:,1] *= H/218.
centers = np.array([[258.,111.],[125.,120.],[424.,107.]], dtype=np.float32)
centers[:,0] *= W/512.
centers[:,1] *= H/218.
scales = np.array([220.,103.,113.], dtype=np.float32)*max(W/512., H/218.)

def basis(x, y, k):
    a = ((x-centers[k,0])/scales[k]).astype(np.float32)
    b = ((y-centers[k,1])/scales[k]).astype(np.float32)
    return np.stack((np.ones_like(a), a, b, a*a, a*b, b*b), axis=1)

def sparse_match():
    s0 = co0[::2,::2,:]
    s1 = co1[::2,::2,:]
    hh, ww = s0.shape[:2]
    ll0 = lab0[::2,::2]
    ll1 = lab1[::2,::2]
    pp0 = p0[::2,::2]
    yy, xx = np.meshgrid(np.arange(2,hh-2,5), np.arange(2,ww-2,5), indexing="ij")
    xx, yy = xx.ravel(), yy.ravel()
    labs = ll0[yy,xx]
    off = np.arange(-6,7,2)
    oy, ox = np.meshgrid(off, off, indexing="ij")
    oy, ox = oy.ravel(), ox.ravel()
    ww0 = np.exp(-.5*(ox**2+oy**2)/(3.8**2)).astype(np.float32)
    dsx = np.arange(-10,24)
    dsy = np.arange(-10,11)
    vy, vx = np.meshgrid(dsy,dsx,indexing="ij")
    vx, vy = vx.ravel(), vy.ravel()
    ncan = len(vx)
    ncx = len(dsx)
    C = np.empty((len(xx),ncan), dtype=np.float32)
    support = np.empty(len(xx), dtype=np.float32)
    for i in range(0,len(xx),20):
        j = min(i+20,len(xx))
        px = xx[i:j,None]+ox[None,:]
        py = yy[i:j,None]+oy[None,:]
        in0 = (px>=0)&(px<ww)&(py>=0)&(py<hh)
        px0 = np.clip(px,0,ww-1)
        py0 = np.clip(py,0,hh-1)
        ml = labs[i:j,None]
        m = ((ll0[py0,px0]==ml)&in0) * ww0[None,:]
        m = m*np.clip(2.6*pp0[py0,px0]-1.58, .06, 1.)
        sw = np.sum(m,axis=1)
        support[i:j] = sw
        A = s0[py0,px0]
        tx = px[:,None,:]+vx[None,:,None]
        ty = py[:,None,:]+vy[None,:,None]
        in1 = (tx>=0)&(tx<ww)&(ty>=0)&(ty<hh)
        tx = np.clip(tx,0,ww-1)
        ty = np.clip(ty,0,hh-1)
        good = in1 & (ll1[ty,tx]==ml[:,None,:])
        D = np.abs(s1[ty,tx]-A[:,None,:,:])
        err = D[:,:,:,0]+.71*D[:,:,:,1]+.71*D[:,:,:,2]+1.13*D[:,:,:,3]
        err = np.where(good, np.minimum(err,30.), 24.)
        C[i:j] = np.sum(err*m[:,None,:],axis=2)/np.maximum(sw[:,None],.001)
    row = np.arange(len(xx))
    ix = np.argmin(C,axis=1)
    best = C[row,ix]
    qx, qy = ix % ncx, ix // ncx
    left = C[row,np.maximum(ix-1,0)]
    right = C[row,np.minimum(ix+1,ncan-1)]
    up = C[row,np.maximum(ix-ncx,0)]
    dn = C[row,np.minimum(ix+ncx,ncan-1)]
    dx = np.clip(.5*(left-right)/np.maximum(left+right-2*best,.001),-.75,.75)
    dy = np.clip(.5*(up-dn)/np.maximum(up+dn-2*best,.001),-.75,.75)
    edge = (qx==0)|(qx==ncx-1)|(qy==0)|(qy==len(dsy)-1)
    dx[edge] = 0
    dy[edge] = 0
    outside = ((vx[None,:]-vx[ix,None])**2+(vy[None,:]-vy[ix,None])**2)>=6
    gap = np.min(np.where(outside,C,1.e3),axis=1)-best
    base = np.clip(support/14.,0,1)**2 / (1.+(best/4.)**2)
    conf = base * (.018+np.minimum(gap,4.)**1.22) * np.where(edge,.16,1.)
    shifts = 2*np.stack((vx[ix]+dx,vy[ix]+dy),axis=1)
    models = np.zeros((3,6,2), dtype=np.float64)
    for k in range(3):
        keep = (labs==k)&(support>3.0)&(best<14.)
        models[k,0] = defaults[k]
        if np.count_nonzero(keep)<7:
            continue
        z = shifts[keep]
        w = conf[keep]
        b = basis(2*xx[keep],2*yy[keep],k)[:,:3].astype(np.float64)
        rel = C[keep]-best[keep,None]
        mode_score = np.sum(np.minimum(rel,7.)*base[keep,None],axis=0)
        mi = np.argmin(mode_score)
        theta = np.zeros((3,2),dtype=np.float64)
        theta[0] = (2*vx[mi], 2*vy[mi])
        ref = theta.copy()
        for width in (5.0,4.0,3.1,2.6,2.4,2.4):
            rr = np.sum((b@theta-z)**2,axis=1)
            wk = w*(1.+rr/(width*width))**-1.38
            reg = (np.sum(wk)+.00001)*np.array([.0008,.0045,.0045])
            mat = b.T@(wk[:,None]*b)+np.diag(reg)
            rhs = b.T@(wk[:,None]*z)+reg[:,None]*ref
            theta = np.linalg.solve(mat,rhs)
        models[k,:3] = theta
    return models

model = sparse_match()
model_seed = model.copy()

def cubic_weights(t):
    t2 = t*t
    t3 = t2*t
    w = (-.5*t+t2-.5*t3, 1.-2.5*t2+1.5*t3,
         .5*t+2.*t2-1.5*t3, -.5*t2+.5*t3)
    d = (-.5+2.*t-1.5*t2, -5.*t+4.5*t2,
         .5+4.*t-4.5*t2, -t+1.5*t2)
    return w,d

def cubic_sample(im,x,y):
    ix = np.floor(x).astype(np.int32)
    iy = np.floor(y).astype(np.int32)
    cx,dx = cubic_weights((x-ix).astype(np.float32))
    cy,dy = cubic_weights((y-iy).astype(np.float32))
    ix = [np.clip(ix+i-1,0,W-1) for i in range(4)]
    iy = [np.clip(iy+i-1,0,H-1) for i in range(4)]
    cx = [a[:,None] for a in cx]
    cy = [a[:,None] for a in cy]
    dx = [a[:,None] for a in dx]
    dy = [a[:,None] for a in dy]
    val = np.zeros((len(x),im.shape[2]),np.float32)
    gx = np.zeros_like(val)
    gy = np.zeros_like(val)
    for j in range(4):
        rr = np.zeros_like(val)
        rg = np.zeros_like(val)
        for i in range(4):
            a = im[iy[j],ix[i]]
            rr += a*cx[i]
            rg += a*dx[i]
        val += rr*cy[j]
        gx += rg*cy[j]
        gy += rr*dy[j]
    return val,gx,gy

def trust(x,y,l):
    ix = np.clip(np.rint(x).astype(np.int32),0,W-1)
    iy = np.clip(np.rint(y).astype(np.int32),0,H-1)
    a = np.clip((p1[iy,ix]-.55)/.45,0.,1.)
    ok = (x>=1.)&(x<=W-2.)&(y>=1.)&(y<=H-2.)&(lab1[iy,ix]==l)
    return a*a*ok

def image_gradient(f):
    px = np.pad(f,((0,0),(1,1),(0,0)),mode="edge")
    py = np.pad(f,((1,1),(0,0),(0,0)),mode="edge")
    return .5*(px[:,2:]-px[:,:-2]), .5*(py[2:]-py[:-2])

bias = np.zeros((3,4), dtype=np.float32)

def refine_models(f0,f1,n_iter,robust_scale):
    fx,fy = image_gradient(f0)
    for k in range(3):
        mask = (lab0[1::2,1::2]==k)&(p0[1::2,1::2]>.65)
        yp,xp = np.nonzero(mask)
        yp,xp = 2*yp+1,2*xp+1
        if len(xp)<32:
            continue
        xx,yy = xp.astype(np.float32),yp.astype(np.float32)
        b = basis(xx,yy,k).astype(np.float64)
        pix = f0[yp,xp]
        gx0,gy0 = fx[yp,xp],fy[yp,xp]
        m0 = np.clip((p0[yp,xp]-.56)/.44,0.,1.)**2
        for it in range(n_iter):
            d = (b@model[k]).astype(np.float32)
            xt,yt = xx+d[:,0],yy+d[:,1]
            warp,gx,gy = cubic_sample(f1,xt,yt)
            rr0 = warp-pix
            rr = rr0-bias[k]
            gx = .83*gx+.17*gx0
            gy = .83*gy+.17*gy0
            aa = np.sum(gx*gx,axis=1)
            ab = np.sum(gx*gy,axis=1)
            bb = np.sum(gy*gy,axis=1)
            w = m0*trust(xt,yt,k)
            tau = robust_scale[k]*(1.+.25*(it==0))
            w *= 1./(1.+np.sum(rr*rr,axis=1)/(tau*tau))
            w *= 1./np.sqrt(1.+(aa+bb)/(25.**2))
            sw = np.sum(w)
            if sw<10:
                break
            mb = np.sum(w[:,None]*rr0,axis=0)/(sw+1.)
            mb[3] = 0.
            bias[k] = .58*bias[k]+.42*np.clip(mb,-3.,3.)
            rr = rr0-bias[k]
            h11 = b.T@((w*aa)[:,None]*b)
            h12 = b.T@((w*ab)[:,None]*b)
            h22 = b.T@((w*bb)[:,None]*b)
            A = np.concatenate((np.concatenate((h11,h12),axis=1),
                                np.concatenate((h12,h22),axis=1)),axis=0)
            r1 = -b.T@(w*np.sum(gx*rr,axis=1))
            r2 = -b.T@(w*np.sum(gy*rr,axis=1))
            ridge = (np.array([.001,.010,.010,.067,.067,.067]) if k==0 else
                     np.array([.008,.032,.032,.21,.21,.21]))*sw
            ridge = np.tile(ridge,2)
            rhs = np.concatenate((r1,r2))+ridge*(model_seed[k]-model[k]).T.ravel()
            A = A+np.diag(ridge+.0008*np.diag(A)+.0001)
            inc = np.linalg.solve(A,rhs).reshape(2,6).T
            cap = np.max(np.abs(b@inc))
            model[k] += inc * min(.96,2.7/(cap+1.e-6))

refine_models(co0,co1,5,(4.2,9.,6.8))
refine_models(mi0,mi1,4,(3.1,7.0,5.0))

U = np.zeros((H,W),np.float32)
V = np.zeros((H,W),np.float32)
for kk in range(3):
    mm = lab0==kk
    flow = basis(XX[mm],YY[mm],kk)@model[kk].astype(np.float32)
    U[mm] = flow[:,0]
    V[mm] = flow[:,1]

def refine_grid(s, f0, f1, rounds, sample_step, lambdas, anchors, taus):
    nx = (W-1)//s+2
    ny = (H-1)//s+2
    nn = nx*ny
    n = 3*nn

    def interpolation(x,y,l):
        ix = x//s
        iy = y//s
        ax = (x-ix*s).astype(np.float32)/s
        ay = (y-iy*s).astype(np.float32)/s
        pos = l*nn+iy*nx+ix
        return (pos,pos+1,pos+nx,pos+nx+1), ((1-ax)*(1-ay),ax*(1-ay),(1-ax)*ay,ax*ay)

    yi,xi = np.meshgrid(np.arange(0,H,sample_step,dtype=np.int32),
                        np.arange(0,W,sample_step,dtype=np.int32),indexing="ij")
    yi,xi = yi.ravel(),xi.ravel()
    l = lab0[yi,xi]
    keep = p0[yi,xi]>.58
    yi,xi,l = yi[keep],xi[keep],l[keep]
    ids, ww = interpolation(xi,yi,l)
    xx,yy = xi.astype(np.float32),yi.astype(np.float32)
    u0,v0 = U[yi,xi],V[yi,xi]
    source = f0[yi,xi]
    gx0,gy0 = image_gradient(f0)
    gx0,gy0 = gx0[yi,xi],gy0[yi,xi]
    wbase = np.clip((p0[yi,xi]-.53)/.47,0.,1.)**2
    tau2 = np.asarray(taus,dtype=np.float32)[l]**2
    bs = bias[l]

    def accum(i, a):
        return np.bincount(i,weights=a,minlength=n).astype(np.float32)

    def splat(a):
        ss = np.zeros(n,np.float32)
        for j in range(4):
            ss += accum(ids[j],ww[j]*a)
        return ss

    def read(a, inds, weights):
        return (a[inds[0]]*weights[0]+a[inds[1]]*weights[1]+
                a[inds[2]]*weights[2]+a[inds[3]]*weights[3])

    mass = splat(np.ones_like(xx))
    cols = np.stack([splat(source[:,i])/np.maximum(mass,1.e-4) for i in range(3)],axis=1)
    scale = float(s*s)/(sample_step*sample_step)
    lamps = np.repeat(np.asarray(lambdas,dtype=np.float32),nn)*scale
    at = np.repeat(np.asarray(anchors,dtype=np.float32),nn)*scale
    node = np.arange(n)
    node_x = node%nx
    node_y = (node%nn)//nx

    def stiffness(d, allowed):
        w = lamps[:-d]*allowed[:-d]
        common = (mass[:-d]>.3)&(mass[d:]>.3)
        delta = cols[:-d]-cols[d:]
        c = np.sum(delta*delta,axis=1)
        contrast = np.where(node[:-d]//nn==1,1.+c/(22.**2),1.+c/(42.**2))
        w *= np.where(common,.21+.79/np.sqrt(contrast),1.)
        return w

    rgh = stiffness(1,node_x<nx-1)
    rgv = stiffness(nx,node_y<ny-1)
    diagreg = at.copy()
    for d,a in ((1,rgh),(nx,rgv)):
        diagreg[:-d] += a
        diagreg[d:] += a

    def regular(a):
        res = at*a
        for d,w in ((1,rgh),(nx,rgv)):
            z = w*(a[:-d]-a[d:])
            res[:-d] += z
            res[d:] -= z
        return res

    ZU,ZV = np.zeros(n,np.float32),np.zeros(n,np.float32)
    zeros = np.zeros(n,dtype=np.float32)
    links = (1,nx,nx+1,nx-1)
    pairs = ((0,1,0),(0,2,1),(0,3,2),(1,2,3),(1,3,1),(2,3,0))
    ww2 = [a*a for a in ww]
    pair_weights = [ww[i]*ww[j] for i,j,d in pairs]

    for it in range(rounds):
        tx = xx+u0+read(ZU,ids,ww)
        ty = yy+v0+read(ZV,ids,ww)
        dest,dx,dy = cubic_sample(f1,tx,ty)
        dx = .88*dx+.12*gx0
        dy = .88*dy+.12*gy0
        r = dest-source-bs
        aa = np.sum(dx*dx,axis=1)
        ab = np.sum(dx*dy,axis=1)
        bb = np.sum(dy*dy,axis=1)
        w = wbase*trust(tx,ty,l)
        w /= (1.+np.sum(r*r,axis=1)/tau2)
        w /= np.sqrt(1.+(aa+bb)/(40.**2))
        aa,ab,bb = w*aa,w*ab,w*bb
        b1 = splat(-w*np.sum(dx*r,axis=1))-regular(ZU)
        b2 = splat(-w*np.sum(dy*r,axis=1))-regular(ZV)
        a0,b0,c0 = diagreg.copy(),zeros.copy(),diagreg.copy()
        for j in range(4):
            a0 += accum(ids[j],ww2[j]*aa)
            b0 += accum(ids[j],ww2[j]*ab)
            c0 += accum(ids[j],ww2[j]*bb)
        sa = [zeros.copy() for d in links]
        sb = [zeros.copy() for d in links]
        sc = [zeros.copy() for d in links]
        for p in range(6):
            i,j,k = pairs[p]
            q = pair_weights[p]
            sa[k] += accum(ids[i],q*aa)
            sb[k] += accum(ids[i],q*ab)
            sc[k] += accum(ids[i],q*bb)
        sa[0][:-1] -= rgh
        sc[0][:-1] -= rgh
        sa[1][:-nx] -= rgv
        sc[1][:-nx] -= rgv
        edges = [(d,sa[k][:-d],sb[k][:-d],sc[k][:-d]) for k,d in enumerate(links)]

        def action(x,y):
            q1 = a0*x+b0*y
            q2 = b0*x+c0*y
            for d,a,b,c in edges:
                q1[:-d] += a*x[d:]+b*y[d:]
                q2[:-d] += b*x[d:]+c*y[d:]
                q1[d:] += a*x[:-d]+b*y[:-d]
                q2[d:] += b*x[:-d]+c*y[:-d]
            return q1,q2

        inv = 1./np.maximum(a0*c0-b0*b0,1.e-7)
        pa,pb,pc = c0*inv,-b0*inv,a0*inv
        x,y = zeros.copy(),zeros.copy()
        r1,r2 = b1,b2
        z1 = pa*r1+pb*r2
        z2 = pb*r1+pc*r2
        p,q = z1.copy(),z2.copy()
        rho = float(np.sum(r1*z1+r2*z2))
        stop = max(rho*2.e-6,1.e-9)
        for _ in range(23 if s>=10 else 20):
            if rho <= stop:
                break
            a,b = action(p,q)
            den = float(np.sum(p*a+q*b))
            if den < 1.e-12:
                break
            t = rho/den
            x += t*p
            y += t*q
            r1 -= t*a
            r2 -= t*b
            z1 = pa*r1+pb*r2
            z2 = pb*r1+pc*r2
            nr = float(np.sum(r1*z1+r2*z2))
            p = z1+(nr/rho)*p
            q = z2+(nr/rho)*q
            rho = nr
        cap = 2.25 if s>=12 else 1.32
        step = np.minimum(.92,cap/np.maximum(np.sqrt(x*x+y*y),.001))
        ZU += step*x
        ZV += step*y
    inds,weights = interpolation(XX.ravel().astype(np.int32),
                                 YY.ravel().astype(np.int32),lab0.ravel())
    U[:,:] += read(ZU,inds,weights).reshape(H,W)
    V[:,:] += read(ZV,inds,weights).reshape(H,W)

refine_grid(24,co0,co1,5,2,(1.0,1.65,2.25),(.065,.11,.15),(3.4,8.,5.9))
refine_grid(12,mi0,mi1,5,1,(2.0,2.75,4.6),(.24,.26,.42),(2.8,6.8,4.8))
refine_grid(6,fi0,fi1,5,1,(3.6,4.8,8.0),(.64,.72,.96),(2.6,6.2,4.35))
refine_grid(3,fi0,fi1,4,1,(6.0,7.3,12.),(1.35,1.45,1.8),(2.45,5.8,4.1))

zero_color = flow_color(0,0)
for yy in range(H):
    canvas.stroke([(0,yy),(max(W-1,.001),yy)],zero_color,width=1,opacity=1)

qu = np.clip(np.rint(4.*U),-2048,2047).astype(np.int32)
qv = np.clip(np.rint(4.*V),-2048,2047).astype(np.int32)
packing = (qu+2048)*4096+(qv+2048)
last = 0
for stride in (1,2,3,4):
    if stride == 1:
        runs = packing
    else:
        runs = np.repeat(packing[:,::stride],stride,axis=1)[:,:W]
    count = H+np.count_nonzero(runs[:,1:]!=runs[:,:-1])
    if count+H <= 100000:
        break
colors = {}
for yy in range(H):
    row = runs[yy]
    cuts = np.flatnonzero(row[1:]!=row[:-1])+1
    left = 0
    for right in list(cuts)+[W]:
        key = int(row[left])
        if key != 2048*4096+2048:
            col = colors.get(key)
            if col is None:
                col = flow_color((key//4096-2048)*.25,(key%4096-2048)*.25)
                colors[key] = col
            end = int(right)-1
            canvas.stroke([(left,yy),(max(end,left+.001),yy)],col,width=1,opacity=1)
        left = int(right)
