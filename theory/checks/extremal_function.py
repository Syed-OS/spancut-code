"""Lower bound of Theorem `sharp`: data with f(y_t)-f*=(1-rho/sqrt(P))^t F for the exact subspace method, k=0.

Coordinates u_0,u_1,...; x_t=y_t-y* has the coordinates r^{j/2} mu^{max(0,t-j)}, grad f(y_t)=g r^{t/2} u_t, f(y_t)-f*=F r^t.
(1) for given P and rho: is there (mu,g,F) such that the interpolation inequalities of the class I<=Hess<=P hold for all
    pairs t<t+n, n<=nmax, all t (worst t), and for *?  (F,g) are found by a scan; the smallest rho is reported.
(2) f is built explicitly, f=|y|^2/2+Moreau envelope of the polyhedral hull, and the subspace method is run on it (QPs)."""
import numpy as np, sys, time
def feas(P,rho,mu,g,nmax,full=False):
    """interval of F allowed by all inequalities (divided by r^t); all head sums bounded by t=0 and t=inf"""
    r=1-rho*P**-.5; p=1/(P-1); q=mu*mu/r
    if not (0<r<1 and q<1): return (1,0)
    h=q/(1-q); n=np.arange(1,nmax+1); mn=mu**n; rn=r**n; lo=-np.inf; hi=np.inf
    s=np.array([(r**np.arange(k)*(1-mu**(k-np.arange(k)))**2).sum() for k in range(1,min(nmax,400)+1)])
    if nmax>400:
        i=np.arange(1,nmax+1); s=np.array([(r**(k-i[:k])*(1-mu**i[:k])**2).sum() for k in range(1,nmax+1)])
    W=s+h*(1-mn)**2; sq=.5*W+.5*p*(g*g*(1+rn)-2*g*(1-mn)+W)
    lo=(sq/(1-rn)).max(); hi=((g*(1-mn)-sq)/(1-rn)).min()
    X=1/(1-r)+h; e=.5*X+.5*p*(g*g-2*g+X); return max(lo,e),min(hi,g-e)
def minrho(P,nmax):
    from scipy.optimize import minimize
    def slack(v,rho): lo,hi=feas(P,rho,1-np.exp(v[0]),np.exp(v[1]),nmax); return -(hi-lo)/P**.5
    a,b=1.,4. if P>20 else 2.9; best=None
    for _ in range(14):
        rho=(a+b)/2; m=min((minimize(slack,[np.log(P**-.25*c),np.log(rho/2*P**.5)],args=(rho,),method='Nelder-Mead',options=dict(maxiter=200)) for c in (.5,1.)),key=lambda s:s.fun)
        if m.fun<=0: b=rho; best=(rho,m.x)
        else: a=rho
    return best
def explicit(P,rho,mu,g,F,N):
    """run argmin over span(gradients) for the explicit function; returns f(y_t)-f*"""
    import cvxpy as cp
    r=1-rho*P**-.5; L=P-1; n=N+2; z=r**(np.arange(n)/2); z[-1]=np.sqrt(r**(N+1)/(1-r))
    X=np.array([[z[j]*(mu**(t-j) if j<t else 1) for j in range(n)] for t in range(N+1)]+[np.zeros(n)]); Gd=np.zeros((N+2,n))
    for t in range(N+1): Gd[t,t]=g*r**(t/2)
    f=np.append(F*r**np.arange(N+1),0.); e=Gd-X; hv=f-(X**2).sum(1)/2          # h=f-|x|^2/2 (y* is the origin)
    slack=min((hv[i]-hv[j]-e[j]@(X[i]-X[j])-((e[i]-e[j])**2).sum()/(2*L)) for i in range(N+2) for j in range(N+2) if i!=j)
    Xi=X-e/L; c=hv-(e**2).sum(1)/(2*L)                                       # Moreau envelope of hull of (Xi,c)
    def model(V):
        al=cp.Variable(N+2,nonneg=True); w=cp.Variable(V.shape[1]) if V.shape[1] else None
        x=X[0]+(V@w if w is not None else 0); pr=cp.Problem(cp.Minimize(cp.sum_squares(x)/2+L/2*cp.sum_squares(x-Xi.T@al)+c@al),[cp.sum(al)==1])
        pr.solve(solver=cp.CLARABEL,tol_gap_abs=1e-13,tol_gap_rel=1e-13,tol_feas=1e-13); xx=X[0]+(V@w.value if w is not None else 0)
        return pr.value,xx,xx+L*(xx-Xi.T@al.value)
    V=np.zeros((n,0)); o=[]
    for t in range(N+1):
        v,x,gr=model(V); o.append(v); gr=gr-V@(V.T@gr); V=np.column_stack([V,gr/np.linalg.norm(gr)])
    return slack,np.array(o)
if __name__=='__main__':
    t0=time.time()
    for P in (10.,30.,100.,1e3,1e4,1e5,1e6):
        nmax=int(min(900,12*P**.5)); b=minrho(P,nmax); rho,x=b; mu,g=1-np.exp(x[0]),np.exp(x[1]); lo,hi=feas(P,rho,mu,g,nmax)
        ts=(np.sqrt(1+8*P)-1)/(2*P)
        print('P=%8.0f  smallest rho of the family %.4f (mu=%.4f g/sqrtP=%.4f F/sqrtP=%.4f); upper bound of the theorem: rho>=%.4f; sqrt2=1.4142'%(P,rho,mu,g/P**.5,lo/P**.5,ts*P**.5),flush=True)
        if P<=100:
            s,o=explicit(P,rho,mu,g,(lo+hi)/2,6); r=1-rho*P**-.5
            print('    explicit function: min interpolation slack %.1e; f(y_t)-f* / (F r^t):'%s,np.round(o/((lo+hi)/2*r**np.arange(7)),6),flush=True)
        if time.time()-t0>50: break
