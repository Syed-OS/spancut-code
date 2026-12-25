# Machine-checked proofs of the main theorem and of the limited memory theorem

Coq 8.18, standard library only. No `Axiom`, no `Admitted`. The files are checked
independently by `coqchk`.

| file | content | paper |
|---|---|---|
| `Outliers.v` | inner product spaces, Bessel, Lemmas `coc`, `gain`, `step`(b), `tau`, `rec`, Corollary `gen` with the first bound, the abstract form of `ratefree` (`process_free`) and `relgap` (`relative_scalar`) | Sections 3, SM5 |
| `Gap.v` | composite problem, Lemma `step`(a), Theorem `main` with the first bound of R_k, `ratefree`, `relgap`, number of iterations | Sections 2.1, 3 |
| `Additive.v` | Proposition `additive`: all scalar inequalities, the polynomial p, the chain argument, final statements | Section SM4 |
| `Spectrum.v` | second bound of R_k (constant C_k); Theorem `main` and Corollary `gen` with the full R_k | Sections 3, SM5 |
| `Memory.v` | Theorem `mem` (q Ritz vectors, arbitrary resets) with Cauchy interlacing | Section 3, Limited memory |
| `Recycling.v` | Proposition `warm`, Corollary `seq` | Sections 3, SM9 |
| `Extra.v` | Corollary `extra` (only N' of the N iterations are those of Algorithm 1, the others arbitrary; covers proximal steps and directions from a preconditioner) with the full R_k, Proposition `proxstep` | Sections 3, SM8 |
| `InstancesMemory.v` | an example in R^2 with a reset that discards a direction satisfies all hypotheses of Theorem `mem`; a sequence of problems for Corollary `seq` | - |
| `Instances.v` | R^n satisfies the axioms used; two small examples satisfy all hypotheses, so the theorems are not vacuous | - |

## Compile

    cd theory/formal
    for f in Outliers Gap Additive Spectrum Instances Memory Recycling InstancesMemory Extra; do coqc -q $f.v; done
    coqchk -silent -o -Q . "" Extra InstancesMemory Recycling Memory Instances Spectrum Additive Gap Outliers   # optional

The order matters. Each file takes about 10 seconds or less (`Memory.v` 20 seconds), `coqchk` about one minute.

## Statements in words

**`extra_A`, `extra_strongly_convex`** (Corollary `extra`). The hypotheses on K, r, D and the e_i are
those of `main_full_A` and `main_full_strongly_convex` below. `extended` describes the changed method: Sp t is an increasing
sequence of linear subspaces, Sp 0 contains the first residual, y t maximizes D over Sp t. In a
regular iteration grad D(y t) enters Sp (t+1) and xh comes from the line search; in any other one
F(xh) does not increase, xh stays in C and K xh - b lies in Sp (t+1). `count reg N` is the number of regular
iterations among the first N. Then (rate), (ratedual), (ratefree) and (relgap) hold with count reg N in place of N. One more
hypothesis than in the paper: D has a maximizer (true in Hilbert spaces). `half_regular`: 2N
iterations contain N regular ones if every second one is regular; `algorithm_extended`: Algorithm 1
is the case that all are regular. **`proximal_step`** is Proposition `proxstep`; its hypothesis m <= F <= m + eta/2 |. - xh|^2 on C is
(models) with eta >= e_t^2.

Notation: Theta(P) = (1 + sqrt(1+8P))/4, so Theta(P) <= sqrt(P/2) + 1/2 (`Theta_le`).

**`corollary_gen`.** H is a real inner product space (vector space axioms and axioms of the
inner product; not necessarily complete or finite dimensional). f : H -> R has directional
derivatives <grad f(y), h>. A is linear and symmetric, A >= I, and f - |.|^2/2 and
<., A.>/2 - f are convex. e_1, ..., e_k are orthonormal (k = 0 allowed), and
<u, A u> <= P |u|^2 for all u orthogonal to them, P >= 1; nothing is assumed about the size of A
on the e_i. y_t minimizes f exactly over S_t = span{grad f(y_0), ..., grad f(y_{t-1})}, and
f(ystar) <= f(u) for all u. Then for all N >= 0

    f(y_N) - f(ystar) <= (f(0) - f(ystar) + |ystar|^2/2) exp(-(N - 2k - 1/2)/Theta(P)),
    f(y_N) - f(ystar) <= 2 (f(0) - f(ystar)) exp(-(N - 2k - 1/2)/Theta(P)),
    f(y_N) - f(ystar) <= 2 (f(0) - f(ystar)) exp(-(N - 2k - 1/2)/(sqrt(P/2) + 1/2)).

`minimizer_galerkin` and `galerkin_minimizer` prove that exact minimization over S_t is equivalent
to y_t in S_t, grad f(y_t) orthogonal to S_t. `corollary_gen_maxmin` allows P + eps for every
eps > 0 in place of P (footnote to assumption (A)); `eigenbasis_outliers` shows that
P = lambda_{k+1}(A) is admissible if A has an orthonormal eigenbasis.

**`gen_full`.** The same with R_k(N), the minimum of exp(-(N-2k-1/2)/Theta(P)) and
exp(-(N-C_k)/sqrt(P)), C_k = 1/2 sum_{i<=k} log(lambda_i/P). Here the e_i are eigenvectors
with eigenvalues lambda_i >= P, since C_k contains the eigenvalues.

**`main_full_A`, `main_full_strongly_convex`** (first bound only: `main_A`,
`main_strongly_convex`). K : X -> H is linear with adjoint K^T (G in the paper), r is a convex
function on a convex set C, x(y) minimizes r + <K^T y, .> over C, and
F(x) = |Kx-b|^2/2 + r(x), D(y) = -|y|^2/2 - <y,b> + min_C (r + <K^T y, .>). The method is Algorithm 1
with full memory: S_1 = span{K xh_1 - b}, y_t maximizes D over S_t,
S_{t+1} = S_t + span{grad D(y_t)}, xh_{t+1} minimizes F over the segment [xh_t, x(y_t)]. Either
(A) is assumed (psi differentiable, B symmetric and >= 0, <., B.>/2 - psi convex), or r is
mu-strongly convex and (A) is proved with B = K K^T/mu. With g_t = F(xh_t) - D(y_t), for all N >= 0:

* F(xh_{N+1}) - F(x) <= g_{N+1} for all x in C;
* g_{N+1} <= g_1 R_k(N);
* D(ystar) - D(y_{N+1}) <= (D(ystar) - D(y_1) + |ystar - z|^2/2) R_k(N) for every z in S_1, and
  <= 2 (D(ystar) - D(y_1)) R_k(N), for every maximizer ystar of D;
* g_{N+1} <= 2 (k+1) P (D(ystar) - D(y_1)) exp(-(N - 2k - 5/2)/Theta(P)) for N > 2k, and D(ystar) - D(y_1) <= F(x) - min_C r for x in C;
* g_{N+1} <= eps (F(x) - min_C r) for x in C if 0 < eps <= 1 and N >= 2k + 5/2 + (sqrt(P/2) + 1/2) log(2 (k+1) P/eps);
* in `Gap.v`: g_{N+1} <= eps g_1 if N >= 2k + 1/2 + (sqrt(P/2) + 1/2) log(1/eps).

In the code index t stands for t+1 of the paper (`gap N` is g_{N+1}).

**`additive_A`, `additive_strongly_convex`, `additive_gen`.** Under the hypotheses of `main_A`,
`main_strongly_convex` and `corollary_gen` the factor exp(-(N-2k-1/2)/Theta) in the bounds for
g_{N+1}/g_1, for (D(ystar) - D(y_{N+1})) / (2(D(ystar) - D(y_1))) and for
(f(y_N) - f(ystar)) / (2(f(0) - f(ystar))) can be replaced by

    exp(-(N - (8/5)(1 + Theta/(2P)) k - 3/4)/Theta).

`additive_factor`: (8/5)(1 + Theta/(2P)) <= 2 for P >= 3.

**`mem_strongly_convex`, `mem_A`** (Theorem `mem`). The composite problem as above, r mu-strongly convex, or r
convex and (A) with B = K K^T/mu. `limited_memory` is Algorithm 1 with S_1 = span{K xh_1 - b}. For every t,
with Sbar = S_t + span{grad D(y_t)}, either S_{t+1} = Sbar, or S_{t+1} = K_t + span{y_t, K xh_{t+1} - b, grad D(y_t)}
with the span K_t of the min(q, dim Sbar) leading Ritz vectors of K K^T on Sbar. Nothing is assumed about the
iterations at which the second case occurs. `leading_ritz`: x_1, ..., x_d is an orthonormal basis of Sbar,
K K^T x_i - theta_i x_i is orthogonal to Sbar, theta_1 >= ... >= theta_d; equal Ritz values may be ordered
arbitrarily. `leading_eigen`: e_1, ..., e_q are orthonormal eigenvectors of K K^T with eigenvalues
sigma_1^2 >= ... >= sigma_q^2 >= sigma_{q+1}^2 >= 0, and <u, K K^T u> <= sigma_{q+1}^2 |u|^2 for all u orthogonal
to them; if dim H < q, the list is filled up with zero vectors and sigma_i = 0. For all k <= q with k = 0 or
sigma_k > 0, rho_0 = 0, rho_k = sigma_{q+1}^2/sigma_k^2, P_k = 1 + sigma_{k+1}^2/mu, and all N >= 0:

* F(xh_{N+1}) - F(x) <= g_{N+1} for all x in C;
* g_{N+1} <= g_1 exp(-((1 - 2 rho_k) N - 2k - 1/2)/Theta(P_k)), and in logarithmic form if g_{N+1} > 0;
* g_{N+1} <= eps g_1 if N >= 3q + 1 + (2.6 sqrt(P_q) + 1) log(1/eps), eps > 0;
* (`memfree`) g_{N+1} <= 2(k+1)/(1 - 2 rho_k) P_k (D(ystar) - D(y_1)) exp(-((1 - 2 rho_k) N - 2k - 5/2)/Theta(P_k))
  if 2 rho_k < 1 and (1 - 2 rho_k) N >= 2k + 5/2, for every maximizer ystar of D;
* (`memrel`) g_{N+1} <= eps (F(x) - min_C r) for x in C if 0 < eps <= 1 and
  N >= 3q + 4 + (2.6 sqrt(P_q) + 1) log(18 (q+1) P_q/eps).

The property of the Ritz vectors that the proof uses is not a hypothesis: `interlacing` and `ritz_property`
prove that <u, K K^T u> <= sigma_{q+1}^2 |u|^2 for u in Sbar orthogonal to K_t. `dim_after_reset`: S_{t+1} has at
most q + 3 dimensions after a reset.

**`warm_strongly_convex`, `warm_A`** (Proposition `warm`). Full memory, S_1 is any finite-dimensional space that
contains K xh_1 - b, e_1, ..., e_k and P as in `main_A`, z_1, ..., z_k in S_1. Then the bounds for g_{N+1} and for
D(ystar) - D(y_{N+1}) hold with 2 sum |e_i - z_i|^2 in place of 2k (first bound of R_k).

**`sequences`** (Corollary `seq`). Problems i = 1, 2, ... with the same K, arbitrary b_i and mu_i-strongly convex
r_i. Problem i takes N_i iterations: the test F(xh_{t+1}) - D(y_t) <= eps_i failed in iteration N_i - 1. Its last
space S_{N_i} plus span{K xh_1 - b_{i+1}} is the first space of problem i+1. Then for all M

    sum_{i<=M} max(0, N_i - 5/2) <= 2k + sum_{i<=M} Theta(1 + sigma_{k+1}^2/mu_i) max(0, log(g_1^(i)/eps_i)).

## Differences from the paper

No error was found in the proofs. The existence of a maximizer of D is a hypothesis here. The formal proof shows that
some things are not needed or are simpler:

1. Lemma `tau` needs neither eigenvectors nor EA = AE. The first bound of R_k and Proposition
   `additive` hold for any k orthonormal vectors with A <= P on their orthogonal complement. In
   Lemma `coc` one takes zeta = (I-E)Delta instead of A^{-1}Delta; the inverse does not occur.
2. The case delta_t = 0 needs no separate treatment in the first bound and in Proposition `additive`:
   the direction is set to 0, and it is not necessary to enlarge H. (In the second bound the case is
   treated separately.)
3. The second bound is proved without determinants and without the inequality of the means:
   1/sqrt(p_t) >= (1 - log(p_t/P)/2)/sqrt(P), and sum_t log(p_t/P) <= sum_{i<=k} log(lambda_i/P)
   follows from k rank one updates (`pM_step`, `log_sum`).
4. In (iii) of Proposition `additive` the difference is decreasing in rho, which replaces the
   convexity argument.
5. Theorem `mem`: only the facts (facts) are used, in particular only the orthogonality of consecutive
   gradients, as in the paper. The case
   delta_t = 0 (Algorithm 1 has then reached the solution) is treated separately, as in the paper: g_{t+1} = 0 and g does not increase. It matters for "at least one dimension is left",
   which uses v_{s+1} in S_{s+1}, v_{s+1} != 0. The bound also holds for N = 0.
6. The count of discarded dimensions is done with traces: for S' in S, T(S) - rho dim S <= T(S') - rho dim S' if
   |Eu|^2 <= rho |u|^2 for u in S orthogonal to S' (`Qd_sub`). The Ritz vectors enter only through this
   inequality (`memory_core`), in agreement with Remark `memrem` (b).

Modelling: gradients are directional derivatives represented by a vector (weaker than Frechet
differentiability). dist(ystar, S_1) is expressed by "for every z in S_1". The existence of the
minimizers x(y), y_t, xh_t and ystar is a hypothesis, as in the paper. The iterations are infinite sequences; in
`sequences` the iterates of a problem after its last iteration do not enter into the statement, but they
are assumed to exist.

Not formalized: the spectral theorem (eigenvectors or the vectors e_i are given), the remark after
Theorem `main`, Remark `memrem`, the last sentence of Corollary `seq` (additional directions in a sequence of
problems), the second bound of R_k for a given start space (`warm`), the limit 8/5 of the factor of k in Proposition
`additive`, lower bounds, and all numerical statements.

## Output of `Print Assumptions`

The same for `corollary_gen`, `corollary_gen_maxmin`, `main_A`, `main_strongly_convex`, `additive_A`,
`additive_strongly_convex`, `additive_gen`, `gen_full`, `main_full_A`, `main_full_strongly_convex`,
`mem_strongly_convex`, `mem_A`, `warm_strongly_convex`, `warm_A`, `sequences`, `extra_A`,
`extra_strongly_convex` (`proximal_step` needs only the second and the third):

    Axioms:
    ClassicalDedekindReals.sig_not_dec : forall P : Prop, {~ ~ P} + {~ P}
    ClassicalDedekindReals.sig_forall_dec
      : forall P : nat -> Prop,
        (forall n : nat, {P n} + {~ P n}) ->
        {n : nat | ~ P n} + {forall n : nat, P n}
    FunctionalExtensionality.functional_extensionality_dep
      : forall (A : Type) (B : A -> Type) (f g : forall x : A, B x),
        (forall x : A, f x = g x) -> f = g
    Classical_Prop.classic : forall P : Prop, P \/ ~ P

These are the axioms on which the real numbers of the standard library rest; the library lemma
`exp_ineq1_le` (1 + x <= exp x) alone has the same list.
