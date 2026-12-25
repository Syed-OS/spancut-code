"""Checks the inequalities behind Corollary `gen` and Theorem `main` on random problems.

Part 1: f(y)=|y|^2/2-<b,y>+sum_i phi_i(c_i.y), 0<=phi_i''<=1, A=I+C C^T with prescribed eigenvalues (outliers up to 1e8).
  sigma_t=max(0,1-a_{t+1}-a_{t+2}),  a_j=|E v_j|^2,  P=lambda_{k+1}
  (D) G_t-G_{t+1} >= sigma_t (delta_t^2+delta_{t+1}^2)/(2P),  G_t=f(y_t)-f*
  (V) Psi_{t+1} <= (1-theta_t) Psi_t,  Psi_t=G_t+|y*-z_t|^2/2+sigma_{t-1} delta_t^2/(2P),
      P theta_t^2+sigma_{t-1} theta_t = sigma_t+sigma_{t-1},  z_{t+1}=(1-theta_t) z_t+theta_t (y_t-grad f(y_t))
  (B) G_N <= 2 G_0 exp(-theta*(N-2k-1/2)),  theta*=(sqrt(1+8P)-1)/(2P)
Part 2: the same with the certified gap g_t=F(xh_t)-L_t of the box constrained problem
  min |Gx-b|^2/2+mu|x|^2/2, l<=x<=u:   (W) g_{t+1}+c_{t+1} <= (1-theta_t)(g_t+c_t), c_t=sigma_{t-1}delta_t^2/(2P).
Slacks are divided by the right-hand side; negative numbers of the size of rounding errors are possible."""
import numpy as np, time
rng=np.random.default_rng(5)
def phi(kind,lo,hi):
    if kind=='quad': return (lambda s:s*s/2),(lambda s:s),(lambda s:np.ones_like(s))
    if kind=='onesided': return (lambda s:np.maximum(s,0)**2/2),(lambda s:np.maximum(s,0)),(lambda s:(s>0)*1.)
    if kind=='logistic':
        sg=lambda s:1/(1+np.exp(-np.clip(s,-700,700)))
        return (lambda s:4*np.logaddexp(0,s)),(lambda s:4*sg(s)),(lambda s:4*sg(s)*(1-sg(s)))
    if kind=='box':  # conjugate of x^2/2 on [lo,hi]
        cl=lambda s:np.clip(s,lo,hi); return (lambda s:s*cl(s)-cl(s)**2/2),cl,(lambda s:((s>lo)&(s<hi))*1.)
def newton(b,C,p,c,V):
    """min over y=V c, semismooth Newton with Armijo line search"""
    CV=C.T@V; Vb=V.T@b; m=V.shape[1]
    F=lambda c:c@c/2-Vb@c+p[0](CV@c).sum()
    for it in range(200):
        s=CV@c; g=c-Vb+CV.T@p[1](s); H=np.eye(m)+CV.T@(p[2](s)[:,None]*CV); d=-np.linalg.solve(H,g)
        if np.sqrt(max(0,-g@d))<1e-14*(1+np.linalg.norm(c)): break
        a=1.;f0=F(c)
        while F(c+a*d)>f0+1e-4*a*(g@d)+1e-15*abs(f0) and a>1e-10: a/=2
        c=c+a*d
    return c
def run(kind,n,m,lam,box=False,Nmax=60,scale=1.):
    U,_=np.linalg.qr(rng.normal(size=(n,n))); W,_=np.linalg.qr(rng.normal(size=(m,m)))
    r=min(n,m); sv=np.sqrt(lam[:r]-1); C=U[:,:r]*sv@W[:,:r].T
    lo=-np.abs(rng.normal(size=m))*scale; hi=np.abs(rng.normal(size=m))*scale
    p=phi(kind,lo,hi); b=rng.normal(size=n)*np.sqrt(np.concatenate([lam[:r],np.ones(n-r)])); b=U@b
    f=lambda y:y@y/2-b@y+p[0](C.T@y).sum(); gr=lambda y:y-b+C@p[1](C.T@y)
    ys=newton(b,C,p,np.zeros(n),np.eye(n)); fs=f(ys)
    # f(y)-f* evaluated without cancellation of f*: Bregman form (grad f(y*)=0)
    def gam(y):
        s0=C.T@ys; s=C.T@y; return (y-ys)@(y-ys)/2+(p[0](s)-p[0](s0)-p[1](s0)*(s-s0)).sum()+gr(ys)@(y-ys)
    V=np.zeros((n,0)); y=np.zeros(n); Y=[];G=[];dl=[];vs=[];g_=[]
    for t in range(Nmax+1):
        if t: y=V@newton(b,C,p,np.concatenate([V[:,:-1].T@y,[0.]]),V)
        g=gr(y); g=g-V@(V.T@g); g=g-V@(V.T@g); d=np.linalg.norm(g); Y.append(y);G.append(gam(y));dl.append(d);g_.append(g);vs.append(g/d)
        V=np.column_stack([V,g/d])
        if G[-1]<1e-9*G[0] or V.shape[1]>=n: break
    N=len(Y)-1; G=np.array(G);dl=np.array(dl);out=[1e9]*4; best=0
    gaps=None
    if box: # x(y)=-clip(C^T y), F(x)=|Cx+b|^2/2.. in the notation f=-D-const: F(x)-L_t from the line search
        q=lambda x:(C@x-b)@(C@x-b)/2+x@x/2   # dual variable y corresponds to x=-phi'(C^T y) with sign: grad f=y-b+C phi'
        Fp=lambda u:(b-C@u)@(b-C@u)/2+u@u/2  # u=phi'(C^T y) in [lo,hi]
        L=[-f(yy) for yy in Y]; u=None; gaps=[]
        u=np.clip(np.zeros(m),lo,hi); 
        # xh_1 must satisfy: b-C xh in S_1; take xh=phi'(0)=0 projected, S_1=span(b-C xh)=span grad f(0)
        uh=[u]
        for t in range(1,N+1):
            gaps.append(Fp(u)-L[t]) ; new=p[1](C.T@Y[t]); dd=new-u; den=(C@dd)@(C@dd)+dd@dd
            a=np.clip(-(-(C@dd)@(b-C@u)+u@dd)/den,0,1) if den>0 else 0; u=u+a*dd
        gaps=np.array(gaps)  # gaps[t-1]=g_t with L_t=D(y_t)
    for k in range(0,8):
        P=lam[k]; E=U[:,:k]; a=np.array([((E.T@v)**2).sum() for v in vs]); sg=np.maximum(0,1-a[:-1]-a[1:]); ts=(np.sqrt(1+8*P)-1)/(2*P)
        out[0]=min(out[0],((G[:-1]-G[1:]-sg*(dl[:-1]**2+dl[1:]**2)/(2*P))/G[:-1]).min())
        z=np.zeros(n); Psi=G[0]+ys@ys/2; sp=0.
        for t in range(N):
            th=(np.sqrt(sp*sp+4*P*(sg[t]+sp))-sp)/(2*P); z=(1-th)*z+th*(Y[t]-g_[t]); Pn=G[t+1]+(ys-z)@(ys-z)/2+sg[t]*dl[t+1]**2/(2*P)
            out[1]=min(out[1],1-Pn/((1-th)*Psi)); Psi=Pn; sp=sg[t]
            best=max(best,G[t+1]/(2*G[0]*np.exp(-ts*(t+1-2*k-.5))))
        if box:
            sp=0.; q0=gaps[0]
            for t in range(1,N):
                th=(np.sqrt(sp*sp+4*P*(sg[t]+sp))-sp)/(2*P); q1=gaps[t]+sg[t]*dl[t+1]**2/(2*P)
                if q1<1e-9*gaps[0]: break
                out[2]=min(out[2],1-q1/((1-th)*q0)); q0=q1; sp=sg[t]
    out[3]=best
    return N,out
if __name__=='__main__':
    t0=time.time(); tot={}
    for trial in range(400):
        if time.time()-t0>50: break
        kind=['quad','onesided','logistic','box'][trial%4]; n=int(rng.integers(25,60)); m=int(rng.integers(25,80)); no=int(rng.integers(0,6))
        P=10**rng.uniform(.3,3); lam=1+(P-1)*rng.uniform(size=n)**rng.uniform(.2,3); lam[:no]=P*10**rng.uniform(0,rng.choice([1,4,7])*np.ones(no)); lam=np.sort(lam)[::-1]
        N,o=run(kind,n,m,lam,box=kind=='box',scale=10**rng.uniform(-1,1.5)*np.sqrt(P)*.3)
        s=tot.setdefault(kind,[0,0,1e9,1e9,1e9,0]); s[0]+=1; s[1]+=N; s[2]=min(s[2],o[0]);s[3]=min(s[3],o[1]);s[4]=min(s[4],o[2]);s[5]=max(s[5],o[3])
    for k,s in tot.items(): print('%-9s problems %3d iterations %5d  min rel. slack (D) %.2e (V) %.2e (W) %s  max error/bound(B) %.3f'%(k,s[0],s[1],s[2],s[3],'%.2e'%s[4] if s[4]<1e8 else '-',s[5]))
