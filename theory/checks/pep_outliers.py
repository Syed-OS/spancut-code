"""Worst case of Algorithm 1 (full memory, exact model steps) by nonconvex performance estimation (dual gap).

f(y)=-D(y)-const = |y|^2/2+<y,b>+r*(-G^*y), mu=1, B=GG^*, h=f-|y|^2/2 convex and B-smooth.
Finite data (y_i,g_i,f_i) are interpolable iff for all i,j
   f_j >= f_i+<g_i,y_j-y_i>+|y_i-y_j|^2/2+|(g_i-g_j)-(y_i-y_j)|^2_{B^{-1}}/2 .
Method: y_0=0, y_t in span(e_1..e_t), g_t=delta_t e_{t+1} (this is orthogonality + S_{t+1}=S_t+span g_t).
B^{-1}=(I-UU^T)/(P-1)+UU^T/H with U (n x k) orthonormal and UNKNOWN: the direction of the outliers is
optimised too.  H=inf is allowed: everything stays well scaled.
maximise f_N-f_* subject to f_0-f_*<=1.   SLSQP, analytic Jacobian, many starts, continuation in H.
usage: pep_outliers.py P NMAX STARTS [K]      writes results/worst_case/pep_P<P>_k<K>.json"""
import os
import numpy as np, sys, json, time
from scipy.optimize import minimize
class PEP:
    def __init__(s,N,P,H,k=1,extra=2):
        s.N,s.P,s.H,s.k=N,P,H,k; s.sc=np.sqrt(P); # gradients are stored divided by sqrt(P)
        s.n=N+1+extra; s.m=N+2 # points 0..N and *
        s.iy=[(t,j) for t in range(1,N+1) for j in range(t)]
        s.ny=len(s.iy); s.nv=s.ny+(N+1)+(N+1)+s.n+(s.n*k if H>P-1 else 0)
        s.pairs=[(i,j) for i in range(s.m) for j in range(s.m) if i!=j]
        s.I=np.array([p[0] for p in s.pairs]); s.J=np.array([p[1] for p in s.pairs])
    def unpack(s,z):
        N,n=s.N,s.n; Y=np.zeros((s.m,n)); G=np.zeros((s.m,n)); f=np.zeros(s.m); p=0
        for (t,j) in s.iy: Y[t,j]=z[p]; p+=1
        for t in range(N+1): G[t,t]=s.sc*z[p+t]
        p+=N+1; f[:N+1]=z[p:p+N+1]; p+=N+1; Y[N+1]=z[p:p+n]; p+=n
        A=z[p:].reshape(n,s.k) if len(z)>p else None
        return Y,G,f,A
    def cons(s,z,jac=False):
        Y,G,f,A=s.unpack(z); I,J=s.I,s.J; n=s.n; c0=1/(s.P-1)
        dy=Y[I]-Y[J]; dg=G[I]-G[J]; q=dg-dy; Kq=c0*q
        if A is not None:
            sg=c0-1/s.H; M=np.linalg.inv(A.T@A); qA=q@A; qAM=qA@M; Kq=Kq-sg*qAM@A.T
        c=f[J]-f[I]+np.sum(G[I]*dy,1)-.5*np.sum(dy*dy,1)-.5*np.sum(q*Kq,1)
        if not jac: return c
        nc=len(I); r=np.arange(nc); N=s.N
        dYi=G[I]-dy+Kq; dGi=dy-Kq; dGj=Kq
        JY=np.zeros((nc,s.m,n)); JY[r,I]+=dYi; JY[r,J]-=dYi
        JG=np.zeros((nc,s.m,n)); JG[r,I]+=dGi; JG[r,J]+=dGj
        Jf=np.zeros((nc,s.m)); Jf[r,J]+=1; Jf[r,I]-=1
        out=[JY[:,[t for t,_ in s.iy],[j for _,j in s.iy]], s.sc*JG[:,range(N+1),range(N+1)], Jf[:,:N+1], JY[:,N+1]]
        if A is not None:
            # d/dA of (sg/2) qA M qA^T : sg*( q (qAM) - A qAM^T qAM )
            JA=sg*(np.einsum('ci,ck->cik',q,qAM)-np.einsum('il,cl,ck->cik',A,qAM,qAM)); out.append(JA.reshape(nc,-1))
        return np.concatenate(out,1)
    def solve(s,z0,maxiter=400):
        off=s.ny+s.N+1
        obj=np.zeros(s.nv); obj[off+s.N]=-1; e0=np.zeros(s.nv); e0[off]=-1
        res=minimize(lambda z:-z[off+s.N],z0,jac=lambda z:obj,method='SLSQP',
          constraints=[dict(type='ineq',fun=s.cons,jac=lambda z:s.cons(z,True)),dict(type='ineq',fun=lambda z:np.array([1-z[off]]),jac=lambda z:e0[None])],
          options=dict(maxiter=maxiter,ftol=1e-13))
        viol=max(0,-s.cons(res.x).min(),res.x[off]-1)
        return -res.fun,viol,res.x
    def start(s,rng):
        N=s.N; z=rng.normal(size=s.nv)*.5
        d=np.abs(rng.normal(size=N+1))*.7**np.arange(N+1); z[s.ny:s.ny+N+1]=d
        z[s.ny+N+1:s.ny+2*N+2]=np.sort(rng.random(N+1))[::-1]
        return z
def best(N,P,H,k,rng,starts,warm=[],budget=25):
    p=PEP(N,P,H,k); b=(0,None); t0=time.time(); vals=[]
    for z0 in list(warm)+[p.start(rng) for _ in range(starts)]:
        if time.time()-t0>budget: break
        try: v,viol,z=p.solve(z0)
        except Exception: continue
        if viol<1e-8 and np.isfinite(v): vals.append(v)
        if viol<1e-8 and v>b[0]: b=(v,z)
    return b[0],b[1],vals
if __name__=='__main__':
    # derivative self test
    rng=np.random.default_rng(1); p=PEP(3,10.,1e3,2); z=p.start(rng); J=p.cons(z,True); h=1e-6
    Jn=np.stack([(p.cons(z+h*e)-p.cons(z-h*e))/(2*h) for e in np.eye(p.nv)],1); print('jac err',abs(J-Jn).max())
    out={}
    if len(sys.argv)<4: sys.exit(__doc__)
    P=float(sys.argv[1]); Nmax=int(sys.argv[2]); starts=int(sys.argv[3]); k=int(sys.argv[4]) if len(sys.argv)>4 else 1
    for N in range(1,Nmax+1):
        row=[]; warm=[]
        v0,z0,vals=best(N,P,P-1,k,rng,starts); row.append(('none',v0,int(sum(x>v0*(1-1e-5) for x in vals)),len(vals)))
        nb=p0=PEP(N,P,P-1,k).nv
        if z0 is not None: warm=[np.concatenate([z0,rng.normal(size=PEP(N,P,10*P,k).nv-nb)]) for _ in range(4)]
        for H in [P**2,P**4,P**8,np.inf]:
            v,z,vals=best(N,P,H,k,rng,starts,warm); row.append((H,v,int(sum(x>v*(1-1e-5) for x in vals)),len(vals)))
            if z is not None: warm=[z]+[z+1e-2*rng.normal(size=len(z)) for _ in range(3)]
        out[N]=row
        print('P=%g N=%d k=%d '%(P,N,k)+' '.join('H=%s: %.6f(%d/%d)'%(('%.0e'%h if h!='none' else h),v,a,b) for h,v,a,b in row),flush=True)
        json.dump({str(a):[(str(h),float(v),x,y) for h,v,x,y in r] for a,r in out.items()},open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../results/worst_case/pep_P%g_k%d.json')%(P,k),'w'))
