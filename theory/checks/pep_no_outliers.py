"""No outlier: convex (SDP) performance estimation, an UPPER bound for the worst case of the subspace method on 1-strongly convex, P-smooth f.
Gram variables of (y_0-y*, y_1-y_0,...,y_N-y_0, g_0..g_N).  Constraints: interpolation, <g_i,g_j>=0, <g_i,y_j-y_0>=0 (j<=i).
Agreement with the local search in pep_outliers.py shows that those values are the exact worst cases."""
import os
import cvxpy as cp, numpy as np, json, sys
def sdp(N,P):
    d=2*N+2; e=np.eye(d); Yv=[e[0]]+[e[0]+e[i] for i in range(1,N+1)]+[np.zeros(d)]; Gv=[e[N+1+i]*np.sqrt(P) for i in range(N+1)]+[np.zeros(d)]
    X=cp.Variable((d,d),PSD=True); f=cp.Variable(N+2); ip=lambda a,b: cp.sum(cp.multiply(X,(np.outer(a,b)+np.outer(b,a))/2)); c=[f[N+1]==0,f[0]<=1]
    for i in range(N+2):
        for j in range(N+2):
            if i==j: continue
            dy=Yv[i]-Yv[j]; q=Gv[i]-Gv[j]-dy
            c.append(f[j]>=f[i]-ip(Gv[i],dy)+.5*ip(dy,dy)+.5/(P-1)*ip(q,q))
    for i in range(N+1):
        for j in range(i): c.append(ip(Gv[i],Gv[j])==0)
        for j in range(1,i+1): c.append(ip(Gv[i],e[j])==0)
    pr=cp.Problem(cp.Maximize(f[N]),c); pr.solve(solver=cp.CLARABEL); return pr.value,pr.status
out={}
for P,Nm in ((2,5),(10,9),(100,8),(10000,4)):
    v=[sdp(N,float(P)) for N in range(1,Nm+1)]; out[P]=v; print('P',P,' '.join('%.6g'%a for a,_ in v),set(b for _,b in v),flush=True)
json.dump({str(a):[x for x,_ in b] for a,b in out.items()},open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../results/worst_case/pep_sdp_nooutlier.json'),'w'))
