"""Finite difference discretizations of an elliptic and a parabolic problem: products with G and its adjoint."""
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as spl
def lap(N):
    h=1/(N+1); T=sp.diags([-np.ones(N-1),2*np.ones(N),-np.ones(N-1)],[-1,0,1])/h**2; I=sp.identity(N); return sp.kron(T,I)+sp.kron(I,T),h
class Ell:
    """-Lap y = u on unit square; H=L2, X=L2. scaled so that plain Euclidean = L2"""
    def __init__(s,N): A,h=lap(N); s.lu=spl.splu(A.tocsc()); s.h=h; s.n=N*N; s.m=N*N; s.cnt=0; g=np.linspace(h,1-h,N); s.X,s.Y=np.meshgrid(g,g,indexing='ij')
    def G(s,u): s.cnt+=1; return s.lu.solve(u)
    def Gt(s,y): s.cnt+=1; return s.lu.solve(y)
class Par:
    """y_t - k Lap y + v.grad y = u ; obs = 'final' or 'all'. implicit Euler, Dirichlet"""
    def __init__(s,N,nt,kappa=0.02,T=1.,obs='final',vel=1.0):
        A,h=lap(N); g=np.linspace(h,1-h,N); X,Y=np.meshgrid(g,g,indexing='ij'); s.X,s.Y=X,Y
        D=sp.diags([-np.ones(N-1),np.ones(N-1)],[-1,1])/(2*h); I=sp.identity(N); vx=(np.sin(np.pi*X)*np.cos(np.pi*Y)).ravel()*vel; vy=(-np.cos(np.pi*X)*np.sin(np.pi*Y)).ravel()*vel
        B=sp.identity(N*N)+T/nt*(kappa*A+sp.diags(vx)@sp.kron(D,I)+sp.diags(vy)@sp.kron(I,D)); s.lu=spl.splu(B.tocsc()); s.tau=T/nt; s.h=h; s.nt=nt; s.N2=N*N; s.obs=obs; s.n=N*N*nt; s.m=N*N*(nt if obs=='all' else 1); s.cnt=0; s.sx=np.sqrt(s.tau)*h; s.sy=(np.sqrt(s.tau) if obs=='all' else 1)*h
    def G(s,x):
        s.cnt+=1; U=x.reshape(s.nt,s.N2)/s.sx; y=np.zeros(s.N2); O=np.empty((s.nt,s.N2)) if s.obs=='all' else None
        for k in range(s.nt):
            y=s.lu.solve(y+s.tau*U[k]); 
            if O is not None: O[k]=y
        return (O.ravel() if O is not None else y)*s.sy
    def Gt(s,r):
        s.cnt+=1; r=r*s.sy; p=np.zeros(s.N2); P=np.empty((s.nt,s.N2)); R=r.reshape(s.nt,s.N2) if s.obs=='all' else None
        for k in range(s.nt-1,-1,-1):
            p=p+(R[k] if R is not None else (r if k==s.nt-1 else 0)); p=s.lu.solve(p,trans='T'); P[k]=p*s.tau
        return P.ravel()/s.sx
