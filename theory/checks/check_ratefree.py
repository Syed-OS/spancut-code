"""Independent test of the bound (ratefree): g_{N+1} <= 2(k+1) P_k (D*-L_1) exp(-(N-2k-5/2)/Theta_k) for N >= 2k+1 and all k, and of its relative form,
with exact model steps, random spectra with up to three outliers, random bounds and starting points.  Prints instances, largest quotient, violations."""
import numpy as np
rng=np.random.default_rng(5)
def model(V,W,b,mu,l,u,c):          # max over y=Vc of D;  W=G'V
    Vb=V.T@b
    def f(c):
        p=W@c; x=np.clip(-p/mu,l,u); return -0.5*c@c-c@Vb+(p@x+0.5*mu*x@x), x
    v,x=f(c)
    for it in range(200):
        g=-c-Vb+W.T@x
        if np.linalg.norm(g)<1e-13*(1+np.linalg.norm(Vb)): break
        fr=(x>l)&(x<u); H=np.eye(len(c))+W[fr].T@W[fr]/mu; d=np.linalg.solve(H,g); s=1.
        while True:
            v2,x2=f(c+s*d)
            if v2>=v+1e-4*s*(g@d) or s<1e-12: break
            s/=2
        c=c+s*d; v,x=v2,x2
    return c,v,x
worst=0; cnt=0; viol=0
for inst in range(400):
    m,n=rng.integers(4,14),rng.integers(5,30); mu=10**rng.uniform(-3,0)
    U=np.linalg.qr(rng.normal(size=(m,m)))[0]; r=min(m,n); Z=np.linalg.qr(rng.normal(size=(n,n)))[0][:,:r]
    s=np.sort(rng.uniform(.1,1,r))[::-1]; o=rng.integers(0,4); s[:o]*=10**rng.uniform(0,4); s=np.sort(s)[::-1]
    G=(U[:,:r]*s)@Z.T; b=rng.normal(size=m)*10**rng.uniform(-1,2); u=rng.uniform(.05,2)*np.ones(n); l=-u*rng.integers(0,2)
    F=lambda x:0.5*np.sum((G@x-b)**2)+0.5*mu*x@x
    xh=np.clip(rng.normal(size=n)*rng.integers(0,2)*3,l,u)
    v=G@xh-b; V=(v/np.linalg.norm(v))[:,None]; W=G.T@V; c=np.zeros(1); L=[];g=[]
    for t in range(m+3):
        c,val,x=model(V,W,b,mu,l,u,c); L.append(val); g.append(F(xh)-val)
        y=V@c; d=x-xh; q=np.sum((G@d)**2)+mu*d@d
        if q>0: xh=xh+np.clip(-((G@xh-b)@(G@d)+mu*xh@d)/q,0,1)*d
        w=G@x-b-y; w-=V@(V.T@w); w-=V@(V.T@w); nw=np.linalg.norm(w)
        if nw<1e-9*(1+np.linalg.norm(b)) or V.shape[1]==m: break
        V=np.c_[V,w/nw]; W=np.c_[W,G.T@(w/nw)]; c=np.r_[c,0]
    Ds=max(L[-1],0); 
    if g[-1]>1e-9*F(xh): continue
    Fs=F(xh); cnt+=1; se=np.r_[s,np.zeros(60)]
    for N in range(1,len(g)):
        if g[N]<1e-9*Fs: break
        for k in range(0,(N-1)//2+1):
            P=1+se[k]**2/mu; Th=.25*(1+np.sqrt(1+8*P)); B=2*(k+1)*P*(Fs-L[0])*np.exp(-(N-2*k-2.5)/Th)
            rel=2*(k+1)*P*Fs*np.exp(-(N-2*k-2.5)/Th)
            worst=max(worst,g[N]/B); viol+=g[N]>B*(1+1e-8) or g[N]>rel*(1+1e-8)
print('instances',cnt,'largest gap/bound',worst,'violations',viol)
