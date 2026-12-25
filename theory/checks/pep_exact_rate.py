"""Exact worst case of exact subspace minimization for k=0 (class I<=Hess<=P) by semidefinite performance estimation.
maximise f(y_N)-f* subject to f(0)-f*<=1, all interpolation inequalities, <g_i,g_j>=0 (i!=j), <g_i,y_j>=0 (j<=i).
The span condition y_t in span(g_0..g_{t-1}) is relaxed, so the value is an upper bound; 'span' is the largest distance of
y_t from that span in the optimal solution: if it is 0, the value is attained by a function of the class."""
import numpy as np, cvxpy as cp, time
def pep(N,P,allpairs=True,crit='f'):
    n=N+1; XX=cp.Variable((n,n),symmetric=True); D=cp.Variable(n); s=cp.Variable(n); U=cp.Variable((n,n)); f=cp.Variable(n)
    L=np.tril(np.ones((n,n))); q=P**.25; p=1/(P-1)     # g=q*ghat, C_ij=<ghat_i,x_j>=C_i0 for j<=i
    C=cp.multiply(L,cp.reshape(s,(n,1),order='C')@np.ones((1,n)))+cp.multiply(1-L,U)
    M=cp.bmat([[XX,C.T],[C,cp.diag(D)]]); c=[M>>0,f[0]<=1]
    for i in range(n):
        for j in range(n):
            if i==j or not(allpairs or j==i+1): continue
            dd=XX[i,i]+XX[j,j]-2*XX[i,j]; gd=q*(C[i,i]-C[i,j]-C[j,i]+C[j,j]); c.append(f[i]>=f[j]+q*(C[j,i]-C[j,j])+dd/2+p/2*(q*q*(D[i]+D[j])-2*gd+dd))
        e=p/2*(q*q*D[i]-2*q*C[i,i]+XX[i,i])+XX[i,i]/2; c.append(0>=f[i]-q*C[i,i]+e)
        if allpairs: c.append(f[i]>=e)
    pr=cp.Problem(cp.Maximize(f[N]),c); pr.solve(solver=cp.CLARABEL)
    w,Q=np.linalg.eigh(M.value); B=(Q*np.sqrt(np.maximum(w,0))).T; X=B[:,:n]; g=B[:,n:]; g=g/np.linalg.norm(g,axis=0)
    span=max([0]+[np.linalg.norm((X[:,t]-X[:,0])-g[:,:t]@(g[:,:t].T@(X[:,t]-X[:,0]))) for t in range(1,n)])
    return pr.value,span,f.value
if __name__=='__main__':
    for P in (10.,100.):
        th=(np.sqrt(1+8*P)-1)/(2*P); old=1.
        print('P=%g  triple momentum rate (1-P^-1/2)^2=%.4f, proved here %.4f, proved before 1-P^-1/2=%.4f'%(P,(1-P**-.5)**2,1-th,1-P**-.5))
        for N in range(1,8):
            v,sp,_=pep(N,P); print('  N=%d worst f(y_N)-f*=%.6f ratio %.4f  span %.1e'%(N,v,v/old,sp),flush=True); old=v
    for P,N in ((10.,20),(30.,24),(100.,34)):
        t=time.time(); v,sp,f=pep(N,P,False); r=f[1:]/f[:-1]; m=N//3
        print('P=%g N=%d (consecutive and * inequalities only): ratio in the middle %.4f = 1-%.4f/sqrt(P)   %.0fs'%(P,N,r[m],(1-r[m])*P**.5,time.time()-t),flush=True)
