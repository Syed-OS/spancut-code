"""The three finite difference problems of the paper: operator, data, mu and bounds."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../src"))
from pde import Ell, Par


def elliptic(N=64, mu=1e-6, target="smooth"):
    op = Ell(N); X, Y = op.X, op.Y
    b = (np.sin(2*np.pi*X)*np.sin(2*np.pi*Y)*np.exp(2*X)/60) if target == "smooth" else \
        (.02*((X-.5)**2+(Y-.4)**2 < .06)-.01*((abs(X-.7) < .1) & (Y > .5)))
    o = np.ones(op.n)*op.h*2
    return op, op.h*b.ravel(), mu, -o, o


def terminal(N=32, nt=40, mu=1e-3):
    op = Par(N, nt, obs="final"); X, Y = op.X, op.Y
    b = (.25*np.sin(np.pi*X)*np.sin(np.pi*Y)*(1+X)*(X+Y > .8)).ravel()*op.sy; w = np.ones(op.n)*op.sx
    return op, b, mu, 0*w, .6*w


def cylinder(N=32, nt=40, mu=1e-3):
    op = Par(N, nt, obs="all"); T = np.linspace(0, 1, nt)[:, None]
    b = (.25*np.sin(np.pi*op.X).ravel()*np.sin(np.pi*op.Y).ravel()*(1+np.sin(4*T))).ravel()*op.sy
    w = np.ones(op.n)*op.sx
    return op, b, mu, 0*w, 1.5*w


PILOTS = {"elliptic 1e-6": elliptic, "terminal 1e-3": terminal, "cylinder 1e-3": cylinder}
