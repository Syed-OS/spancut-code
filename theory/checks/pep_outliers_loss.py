"""Iterations lost to k INFINITE outliers (H=inf) against the no-outlier worst case, N up to Nmax.
W0(N): worst reduction of the dual gap without outlier, Wk(N) with k outliers of size H=inf.
lost(N) = N - N0 where log W0 (piecewise linear in N, W0(0)=1) takes the value log Wk(N) at N0.
Values are local maxima (lower estimates of the true worst case), multi-start with warm starts from N-1.
usage: pep_outliers_loss.py P NMAX K,K,...      for example  10 6 0,1,2; writes results/worst_case/pep_long_P<P>.json"""
import os
import sys, json, numpy as np
from pep_outliers import PEP
import time
def lift(pa,pb,z,rng,eps):
    """embed an N-step solution in the N+1 step problem (perturbed)"""
    Y,G,f,A=pa.unpack(z); N=pb.N; z2=pb.start(rng)*eps; q=0
    for (t,j) in pb.iy:
        z2[q]+= Y[t,j] if t<=pa.N else (Y[pa.N,j] if j<pa.N else 0); q+=1
    d=np.array([G[t,t] for t in range(pa.N+1)]+[.6*G[pa.N,pa.N]])/pa.sc; z2[q:q+N+1]+=d; q+=N+1
    z2[q:q+N+1]+=np.r_[f[:pa.N+1],.5*f[pa.N]]; q+=N+1
    z2[q:q+pa.n]+=Y[pa.N+1]; q+=pb.n
    if A is not None:
        z2[q:]=(rng.normal(size=(pb.n,pb.k))*eps+np.r_[A,np.zeros((1,pb.k))]).ravel()
    return z2
def curve(P,H,k,Nmax,starts,rng,budget):
    out=[];prev=None
    for N in range(1,Nmax+1):
        p=PEP(N,P,H,k); b=(0,None); t0=time.time(); vals=[]
        cand=([lift(prev[0],p,prev[1],rng,e) for e in (.01,.03,.1,.1,.3)] if prev else [])+[p.start(rng) for _ in range(starts)]
        for z0 in cand:
            if time.time()-t0>budget: break
            try: v,viol,z=p.solve(z0,600)
            except Exception: continue
            if viol<1e-8 and np.isfinite(v):
                vals.append(v)
                if v>b[0]: b=(v,z)
        out.append((b[0],int(sum(x>b[0]*(1-1e-5) for x in vals)),len(vals))); prev=(p,b[1]) if b[1] is not None else prev
    return out
if __name__=='__main__':
    rng=np.random.default_rng(5); res={}
    if len(sys.argv)<4: sys.exit(__doc__)
    P=float(sys.argv[1]); Nmax=int(sys.argv[2]); ks=[int(a) for a in sys.argv[3].split(',')]
    W0=curve(P,P-1,1,Nmax,4,rng,8); l0=np.r_[0,np.log([a[0] for a in W0])]
    print('P=%g no outlier: '%P+' '.join('%.4g'%a[0] for a in W0),flush=True); res['0']=W0
    for k in ks:
        W=curve(P,np.inf,k,Nmax,8,rng,12); lk=np.log([max(a[0],1e-300) for a in W])
        lost=[N-float(np.interp(-lk[N-1],-l0,np.arange(Nmax+1))) for N in range(1,Nmax+1)]
        print('P=%g k=%d H=inf: '%(P,k)+' '.join('%.4g(%d/%d)'%a for a in W)); print('   lost iterations: '+' '.join('%.3f'%a for a in lost),flush=True)
        res[str(k)]=dict(W=W,lost=lost)
    json.dump(dict(P=P,Nmax=Nmax,curves=res),open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../results/worst_case/pep_long_P%g.json')%P,'w'))
