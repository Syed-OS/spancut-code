"""Subspace method with proximal term: w_{t+1}=argmin_{S_{t+1}} f+kappa/2|y-w_t|^2, S_{t+1}=S_t+span grad f(w_t).
Semidefinite performance estimation for k=0 (span condition relaxed: upper bounds of the worst case):
g_t=G_t-kappa(w_t-w_{t-1}), G_t orthogonal to S_t.  Quantity: f(w_N)-f* for f(0)-f*<=1; mean ratio of the last two steps.
Before that: random problems with outliers (proof of Theorem `prox`(b)): the inequality (i3) and the displayed estimate of
V_{t+1}-(1-beta)V_t with random beta,u,u' are tested; the error is compared with 18 F_0 exp(-2(N-6k-2)/sqrt(P_k))."""
import numpy as np, cvxpy as cp, time
from check_general_functions import phi,newton
rng=np.random.default_rng(3)
def run(kind,n,m,lam,k,Nmax=60):
    U,_=np.linalg.qr(rng.normal(size=(n,n))); W,_=np.linalg.qr(rng.normal(size=(m,m))); r=min(n,m); C=U[:,:r]*np.sqrt(lam[:r]-1)@W[:,:r].T
    P=lam[k]; ka=.5*np.sqrt(P); nu=ka**-.5 if ka>1 else .5; E=U[:,:k]; sc=np.sqrt(P)
    p=phi(kind,-np.abs(rng.normal(size=m))*sc,np.abs(rng.normal(size=m))*sc); b=U@(rng.normal(size=n)*np.sqrt(np.concatenate([lam[:r],np.ones(n-r)])))
    ys=newton(b,C,p,np.zeros(n),np.eye(n)); s0=C.T@ys; q=tuple((lambda s,f=f:f(s)/(1+ka)) for f in p); gr=lambda y:y-b+C@p[1](C.T@y)
    def h(y): s=C.T@y; return (p[0](s)-p[0](s0)-p[1](s0)*(s-s0)).sum()
    w=np.zeros(n); wp=w; S=np.zeros((n,0)); D=[]
    for t in range(Nmax+1):
        G=gr(w)+ka*(w-wp); G=G-S@(S.T@G); G=G-S@(S.T@G); de=np.linalg.norm(G); X=w-ys; H=h(w); PX=S@(S.T@X)
        D.append(dict(h=H,T=((X-PX)**2).sum(),s=(PX**2).sum(),de=de,v=-G/de,X=X,PX=PX,F=H+X@X/2,dm=w-wp))
        S=np.column_stack([S,-G/de])
        if D[-1]['F']<1e-9*D[0]['F'] or S.shape[1]>=n: break
        wn=S@newton((b+ka*w)/(1+ka),C,q,np.concatenate([S[:,:-1].T@w,[0.]]),S); wp,w=w,wn
    a=np.array([((E.T@d['v'])**2).sum() for d in D]); sg=np.maximum(0,1-a[:-1]-a[1:]); o=[1e9,1e9]; lo=(ka+1)**2/(P*nu); N=len(D)-1
    for t in range(N):
        A,B=D[t],D[t+1]; d=B['dm']; z=A['v']@ys; Y=A['PX']+A['v']*(A['v']@A['X']); dd=d@d; dm=A['dm']@A['dm']; g=(1-nu)*sg[t]/(2*P)
        o[0]=min(o[0],(A['h']-(ka+1)*dd-Y@d-g*(A['de']**2+B['de']**2)+lo*(dd+dm)-B['h'])/D[t]['F'])
        for _ in range(5):
            be=rng.random()/max(ka,1); u,u1=rng.random(2)/8; ta=(1-nu)*(sg[t-1] if t else 0)/(2*P)
            V=A['h']+A['T']+u*A['s']+ka/2*dm+ta*A['de']**2; V1=B['h']+B['T']+u1*B['s']+ka/2*dd+g*B['de']**2
            R=be*A['de']*z-(1-be)*(1-u)*z*z-(g+(1-be)*ta)*A['de']**2-((be+(1-be)*u)*(Y@Y)+be*ka*(A['dm']@Y)+((1-be)*ka/2-lo)*dm+(ka/2+1-lo)*dd+Y@d-u1*((Y+d)@(Y+d)))
            o[1]=min(o[1],((1-be)*V+R-V1)/V)
    return N,o,max(D[t]['F']/(18*D[0]['F']*np.exp(-2*(t-6*k-2)/np.sqrt(P))) for t in range(N+1))
def pep(N,P,kap):
    n=2*(N+1); G=cp.Variable((n,n),PSD=True); f=cp.Variable(N+1); I=np.eye(n); X=[I[t] for t in range(N+1)]+[np.zeros(n)]
    q=P**.25; H=[q*I[N+1+t] for t in range(N+1)]; g=[H[t]-(kap*(X[t]-X[t-1]) if t else 0) for t in range(N+1)]+[np.zeros(n)]; F=[f[t] for t in range(N+1)]+[0.]
    ip=lambda a,b: cp.sum(cp.multiply(G,(np.outer(a,b)+np.outer(b,a))/2)); c=[f[0]<=1]
    for i in range(N+2):
        for j in range(N+2):
            if i==j or not (j==N+1 or i==N+1 or abs(i-j)==1): continue
            d=X[i]-X[j]; e=g[i]-g[j]-d; c.append(F[i]>=F[j]+ip(g[j],d)+ip(d,d)/2+ip(e,e)/2/(P-1))
    for i in range(N+1):
        for j in range(i): c.append(ip(H[i],H[j])==0)
        for j in range(1,i+1): c.append(ip(H[i],X[j]-X[0])==0)
    pr=cp.Problem(cp.Maximize(F[N]),c); pr.solve(solver=cp.CLARABEL); return pr.value
if __name__=='__main__':
    t0=time.time(); tot={}
    for trial in range(200):
        if time.time()-t0>25: break
        kind=['quad','onesided','logistic','box'][trial%4]; n=int(rng.integers(30,60)); m=int(rng.integers(30,80)); k=int(rng.integers(0,4)); P=10**rng.uniform(.8,3)
        lam=1+(P-1)*rng.uniform(size=n)**rng.uniform(.2,2); lam[:k]=P*10**rng.uniform(0,rng.choice([1,4,6]),size=k); lam=np.sort(lam)[::-1]; N,o,q=run(kind,n,m,lam,k)
        s=tot.setdefault(kind,[0,0,1e9,1e9,0]); s[0]+=1; s[1]+=N; s[2]=min(s[2],o[0]); s[3]=min(s[3],o[1]); s[4]=max(s[4],q)
    for kd,s in tot.items(): print('%-9s problems %3d iterations %5d  min rel. slack (i3) %.1e  (V) %.1e  max error/bound %.3f'%(kd,*s),flush=True)
    t0=time.time()
    for P,N in ((10.,10),(100.,14),(1000.,18)):
        for m in (0.,.25,.5,1.):
            a,b=pep(N-2,P,m*P**.5),pep(N,P,m*P**.5); r=(b/a)**.5
            print('P=%g kappa=%.2f sqrt(P): f(w_N)-f*=%.3e, ratio at N=%d: %.4f=1-%.3f/sqrt(P)   (triple momentum 1-%.3f/sqrt(P)) %.0fs'%(P,m,b,N,r,(1-r)*P**.5,2-P**-.5,time.time()-t0),flush=True)
            if time.time()-t0>30: break
