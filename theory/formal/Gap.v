(* ==================================================================
   Theorem main with the first bound of E_k for the composite problem
        min 1/2 |K x - b|^2 + r(x),   K is the operator G of the paper.

   Main results
     main_A                 under assumption (A) of the paper
     main_strongly_convex   for mu-strongly convex r, B = (1/mu) K K^T;
                            here (A) is proved
     gradD_gradient         formula for the gradient of D
   Both contain (rate), (ratedual), (ratefree) and the number of
   iterations for a given accuracy. Spectrum.v adds the second bound.

   Modelling: r is a real function on a set C (its domain), infinity
   outside; xm y is a minimizer of r + <K^T y, .>, assumed to exist as in
   the paper. Index t here is t+1 in the paper: xh 0, y 0, gap 0 are
   xh_1, y_1, g_1, and gap N is g_{N+1}. K^T is the adjoint, Ks in the code.
   Additional hypotheses compared with the paper: none.
   ================================================================== *)
Require Import Reals Lra Lia Psatz.
Require Import Outliers.
Open Scope R_scope.

(* r + indicator of its domain C; mu-strongly convex on C (mu = 0: convex) *)
Definition strongly_convex_on {X : IPS} (C : X -> Prop) (r : X -> R) (mu : R) : Prop :=
  forall u v s, C u -> C v -> 0 <= s <= 1 ->
    C (add (smul (1 - s) u) (smul s v)) /\
    r (add (smul (1 - s) u) (smul s v))
      <= (1 - s) * r u + s * r v - mu / 2 * (s * (1 - s)) * ip (sub u v) (sub u v).

Definition adjoint {X H : IPS} (K : X -> H) (Ks : H -> X) : Prop :=
  forall x y, ip (K x) y = ip x (Ks y).

Definition linop {X H : IPS} (K : X -> H) : Prop :=
  (forall u v, K (add u v) = add (K u) (K v)) /\ (forall c u, K (smul c u) = smul c (K u)).

Lemma sc_weaken : forall (X : IPS) (C : X -> Prop) (r : X -> R) mu, 0 <= mu ->
  strongly_convex_on C r mu -> strongly_convex_on C r 0.
Proof.
  intros X C r mu Hmu Sc u v s Cu Cv Hs. destruct (Sc u v s Cu Cv Hs) as [Q1 Q2]. split; [exact Q1|].
  assert (N0 := ip_pos _ (sub u v)).
  assert (0 <= mu / 2 * (s * (1 - s)) * ip (sub u v) (sub u v)).
  { apply Rmult_le_pos; [|exact N0]. apply Rmult_le_pos; [lra|nra]. }
  lra.
Qed.

Section Composite.
Context {X H : IPS}.
Variables (C : X -> Prop) (r : X -> R) (K : X -> H) (Ks : H -> X) (b : H) (xm : H -> X).

(* primal and dual function, gradient of the dual function;
   xm y minimizes r + <K^* y, .> over the domain C of r *)
Definition F (x : X) : R := / 2 * ip (sub (K x) b) (sub (K x) b) + r x.
Definition D (y : H) : R := - / 2 * ip y y - ip y b + (r (xm y) + ip (Ks y) (xm y)).
Definition gradD (y : H) : H := sub (sub (K (xm y)) b) y.
Definition model_minimizer : Prop :=
  forall y, C (xm y) /\ forall x, C x -> r (xm y) + ip (Ks y) (xm y) <= r x + ip (Ks y) x.

Hypothesis Klin : linop K.
Hypothesis Kadj : adjoint K Ks.
Hypothesis Hxm : model_minimizer.

Lemma Ks_add : forall u v, Ks (add u v) = add (Ks u) (Ks v).
Proof.
  intros u v. apply vext. set (w := sub _ _). unfold w at 2. ips. rewrite <- !Kadj. ips. ring.
Qed.
Lemma Ks_smul : forall c u, Ks (smul c u) = smul c (Ks u).
Proof.
  intros c u. apply vext. set (w := sub _ _). unfold w at 2. ips. rewrite <- !Kadj. ips. ring.
Qed.

(* weak duality with the exact expression of the gap *)
Lemma gap_formula : forall x y,
  F x - D y = / 2 * ip (sub (sub (K x) b) y) (sub (sub (K x) b) y)
              + ((r x + ip (Ks y) x) - (r (xm y) + ip (Ks y) (xm y))).
Proof.
  intros x y. unfold F, D. rewrite (ip_sym _ (Ks y) x), <- Kadj. ips.
  rewrite (ip_sym _ y (K x)), (ip_sym _ b (K x)), (ip_sym _ b y). field.
Qed.

Lemma weak_duality : forall x y, C x -> D y <= F x.
Proof.
  intros x y Cx. assert (E := gap_formula x y). assert (Q := proj2 (Hxm y) x Cx).
  assert (N := ip_pos _ (sub (sub (K x) b) y)). lra.
Qed.

(* -D as a function f with gradient -gradD *)
Definition fD (y : H) : R := - D y.
Definition gfD (y : H) : H := smul (-1) (gradD y).

Lemma fD_lower : lower_bound fD gfD.
Proof.
  intros y z. unfold psi_of, fD, D, gfD, gradD.
  assert (Q := proj2 (Hxm z) (xm y) (proj1 (Hxm y))).
  rewrite (ip_sym _ (Ks z) (xm y)), <- Kadj in Q. rewrite (ip_sym _ (Ks y) (xm y)), <- Kadj.
  assert (S1 := ip_sym _ b y). assert (S2 := ip_sym _ b z). assert (S3 := ip_sym _ z y).
  ips. lra.
Qed.

Lemma sq_bound : forall m p q w : R, 0 < m -> forall (u x : X),
  - (/ m) * / 2 * ip u u <= m / 2 * ip x x + ip u x.
Proof.
  intros m _ _ _ Hm u x. assert (N := ip_pos _ (add (smul m x) u)). revert N. ips.
  rewrite (ip_sym _ x u). intro N. apply Rmult_le_reg_l with (2 * m); [lra|].
  replace (2 * m * (- / m * / 2 * ip u u)) with (- ip u u) by (field; lra). lra.
Qed.

(* minimality plus strong convexity: quadratic growth *)
Lemma growth : forall mu, 0 <= mu -> strongly_convex_on C r mu -> forall y x, C x ->
  r x + ip (Ks y) x >= r (xm y) + ip (Ks y) (xm y) + mu / 2 * ip (sub x (xm y)) (sub x (xm y)).
Proof.
  intros mu Hmu Sc y x Cx. destruct (Hxm y) as [C0 M]. set (q := ip (sub x (xm y)) (sub x (xm y))).
  assert (Hq : 0 <= q) by apply ip_pos.
  assert (E : forall s, 0 < s < 1 ->
    mu / 2 * (1 - s) * q <= r x + ip (Ks y) x - (r (xm y) + ip (Ks y) (xm y))).
  { intros s Hs. destruct (Sc x (xm y) (1 - s) Cx C0 ltac:(lra)) as [C1 S1].
    specialize (M _ C1). fold q in S1. revert M. ips. intro M.
    apply Rmult_le_reg_l with s; [lra|]. nra. }
  apply Rle_ge. set (d := r x + ip (Ks y) x - (r (xm y) + ip (Ks y) (xm y))) in *.
  assert (W : mu / 2 * q <= d); [|unfold d in W; lra].
  destruct (Rle_dec (mu/2*q) d) as [|N]; [assumption|exfalso].
  assert (E0 := E (/2) ltac:(lra)). set (w := mu/2*q) in *.
  assert (W0 : 0 <= w) by (unfold w; apply Rmult_le_pos; lra).
  assert (0 <= d) by (unfold w in *; lra).
  assert (Es := E ((w - d)/(2*w))). assert (w > 0) by lra.
  assert (R1 : 0 < (w-d)/(2*w) < 1).
  { split; [apply Rmult_lt_0_compat; [lra|apply Rinv_0_lt_compat; lra]|].
    apply Rmult_lt_reg_r with (2*w); [lra|]. replace ((w-d)/(2*w)*(2*w)) with (w-d) by (field; lra). lra. }
  specialize (Es R1).
  replace (mu/2*(1 - (w-d)/(2*w))*q) with (w * (1 - (w-d)/(2*w))) in Es by (unfold w; ring).
  replace (w*(1-(w-d)/(2*w))) with ((w+d)/2) in Es by (field; lra). lra.
Qed.

(* assumption (A) with B = (1/mu) K K^* *)
Lemma fD_upper : forall mu, 0 < mu -> strongly_convex_on C r mu ->
  upper_bound fD gfD (fun u => smul (/ mu) (K (Ks u))).
Proof.
  intros mu Hmu Sc y z. unfold psi_of, fD, D, gfD, gradD.
  assert (Q := growth mu ltac:(lra) Sc y (xm z) (proj1 (Hxm z))).
  assert (S := sq_bound mu 0 0 0 Hmu (Ks (sub z y)) (sub (xm z) (xm y))).
  assert (E1 : ip (Ks (sub z y)) (sub (xm z) (xm y)) =
     ip (Ks z) (xm z) - ip (Ks y) (xm z) - ip (Ks z) (xm y) + ip (Ks y) (xm y)).
  { unfold sub at 1. rewrite Ks_add, Ks_smul. ips. ring. }
  rewrite E1 in S.
  assert (E2 : ip (sub z y) (smul (/ mu) (K (Ks (sub z y)))) = / mu * ip (Ks (sub z y)) (Ks (sub z y))).
  { rewrite ip_smul_r, (ip_sym _ (sub z y)), Kadj. ring. }
  rewrite E2.
  assert (E3 : ip (sub (smul (-1) (sub (sub (K (xm y)) b) y)) y) (sub z y) =
     - (ip (Ks z) (xm y) - ip (Ks y) (xm y)) + ip z b - ip y b).
  { rewrite (ip_sym _ (Ks z)), (ip_sym _ (Ks y)), <- !Kadj. ips.
    rewrite (ip_sym _ b y), (ip_sym _ b z). ring. }
  rewrite E3. lra.
Qed.

Lemma B_linear : forall c, linear (fun u => smul c (K (Ks u))).
Proof.
  intro c. destruct Klin as [L1 L2]. split; intros.
  - rewrite Ks_add, L1. apply smul_add.
  - rewrite Ks_smul, L2. apply vext. ips. ring.
Qed.

(* ------------------------------------------------------------------ *)
(* The algorithm with full memory. Index t here is index t+1 of the     *)
(* paper: xh 0 is the starting point, y t maximizes D over S_{t+1}      *)
(* = span { K xh_0 - b, grad D(y 0), ..., grad D(y (t-1)) }.            *)
(* ------------------------------------------------------------------ *)
Variables (xh : nat -> X) (y : nat -> H).

Definition gens (j : nat) : H :=
  match j with O => sub (K (xh 0%nat)) b | S i => gradD (y i) end.

Definition segment (u v : X) (s : R) : X := add (smul (1 - s) u) (smul s v).

Definition algorithm : Prop :=
  C (xh 0%nat) /\
  (forall t, span gens (S t) (y t) /\ forall u, span gens (S t) u -> D u <= D (y t)) /\
  (forall t, exists s, 0 <= s <= 1 /\ xh (S t) = segment (xh t) (xm (y t)) s /\
     forall s', 0 <= s' <= 1 -> F (xh (S t)) <= F (segment (xh t) (xm (y t)) s')).

(* the certified gap; g_{t+1} in the paper *)
Definition gap (t : nat) : R := F (xh t) - D (y t).

Hypothesis Alg : algorithm.
Hypothesis Sc0 : strongly_convex_on C r 0.
Variable B : H -> H.
Hypothesis Blin : linear B.
Hypothesis upp : upper_bound fD gfD B.

Lemma xh_dom : forall t, C (xh t).
Proof.
  destruct Alg as [C0 [_ A]]. induction t; [exact C0|].
  destruct (A t) as [s [Hs [-> _]]]. apply (Sc0 _ _ s IHt (proj1 (Hxm (y t))) Hs).
Qed.

Lemma orth_gens : forall t j, (j <= t)%nat -> ip (gens j) (gfD (y t)) = 0.
Proof.
  intros t j L. destruct Alg as [_ [A _]]. destruct (A t) as [A1 A2]. rewrite ip_sym.
  apply (line_min fD gfD B Blin upp). intro s. unfold fD. apply Ropp_le_contravar, A2.
  apply span_add; [exact A1|]. apply span_smul, span_gen. lia.
Qed.

Lemma orth_gg : forall t j, (j < t)%nat -> ip (gfD (y t)) (gfD (y j)) = 0.
Proof.
  intros t j L. assert (E := orth_gens t (S j) L). simpl in E. rewrite ip_sym.
  unfold gfD at 1. rewrite ip_smul, E. ring.
Qed.

Lemma orth_span : forall t s u, (s <= t)%nat -> span gens (S s) u -> ip (gfD (y t)) u = 0.
Proof.
  intros t s u L E. rewrite ip_sym. apply (span_orth _ _ _ _ E). intros j Hj.
  apply orth_gens. lia.
Qed.

Lemma orth_y : forall t j, (j <= t)%nat -> ip (gfD (y t)) (y j) = 0.
Proof. intros t j L. apply (orth_span t j); [exact L|]. apply (proj1 (proj2 Alg)). Qed.

(* third fact of (facts): K xh_t - b lies in S_t *)
Lemma residual_span : forall t, span gens (S t) (sub (K (xh t)) b).
Proof.
  induction t; [apply (span_last gens 0)|].
  destruct Alg as [_ [A1 A2]]. destruct (A2 t) as [s [Hs [E _]]].
  assert (E2 : sub (K (xh (S t))) b =
    add (smul (1 - s) (sub (K (xh t)) b)) (smul s (add (y t) (gens (S t))))).
  { rewrite E. unfold segment. rewrite (proj1 Klin), !(proj2 Klin). simpl. unfold gradD.
    apply vext. ips. ring. }
  rewrite E2. apply span_add; apply span_smul.
  - apply span_S. exact IHt.
  - apply span_add; [apply span_S, A1|]. apply span_last.
Qed.

Definition Gsq t := ip (gfD (y t)) (gfD (y t)).

(* F at the new point x_{t+1} = xm (y t): second equation of (grad) *)
Lemma gap_new_point : forall z, F (xm z) - D z = / 2 * ip (gfD z) (gfD z).
Proof. intro z. rewrite gap_formula. unfold gfD, gradD. ips. ring. Qed.

(* Lemma step (a) *)
Lemma gap_step : forall t th, 0 <= th <= 1 ->
  gap (S t) <= (1 - th) * gap t + / 2 * (th * th) * Gsq t - (fD (y t) - fD (y (S t))).
Proof.
  intros t th Hth. unfold gap. destruct (proj2 (proj2 Alg) t) as [s [_ [_ M]]].
  specialize (M th Hth). set (x := segment (xh t) (xm (y t)) th) in *.
  assert (Cx := xh_dom t). destruct (Hxm (y t)) as [Cp _].
  destruct (Sc0 _ _ th Cx Cp Hth) as [_ S1]. fold (segment (xh t) (xm (y t)) th) in S1. fold x in S1.
  assert (Q := gap_formula x (y t)). assert (Q0 := gap_formula (xh t) (y t)).
  set (a := sub (sub (K (xh t)) b) (y t)) in *.
  assert (E : sub (sub (K x) b) (y t) = add (smul (1 - th) a) (smul (- th) (gfD (y t)))).
  { unfold x, segment, a, gfD, gradD. rewrite (proj1 Klin), !(proj2 Klin). apply vext. ips. ring. }
  assert (O : ip (gfD (y t)) a = 0).
  { unfold a. unfold sub at 1. rewrite ip_add_r, ip_smul_r, orth_y by lia.
    rewrite (orth_span t t _ (le_n t) (residual_span t)). ring. }
  assert (E2 : ip (sub (sub (K x) b) (y t)) (sub (sub (K x) b) (y t)) =
     (1 - th) * (1 - th) * ip a a + th * th * Gsq t).
  { rewrite E. unfold Gsq. ips. rewrite (ip_sym _ a (gfD (y t))), O. ring. }
  rewrite E2 in Q.
  assert (E3 : ip (Ks (y t)) x = (1 - th) * ip (Ks (y t)) (xh t) + th * ip (Ks (y t)) (xm (y t))).
  { unfold x, segment. ips. ring. }
  rewrite E3 in Q. assert (N := ip_pos _ a). unfold fD.
  assert (N2 : (1 - th) * (1 - th) * ip a a <= (1 - th) * ip a a).
  { apply Rmult_le_compat_r; [exact N|]. clear - Hth. nra. }
  assert (F (xh t) = D (y t) + / 2 * ip a a
     + (r (xh t) + ip (Ks (y t)) (xh t) - (r (xm (y t)) + ip (Ks (y t)) (xm (y t))))) as -> by lra.
  lra.
Qed.

Lemma gap_pos : forall t, 0 <= gap t.
Proof. intro t. assert (Q := weak_duality (xh t) (y t) (xh_dom t)). unfold gap. lra. Qed.

Lemma gap_mono : forall t n, gap (n + t) <= gap t.
Proof.
  intros t n; induction n; [simpl; lra|]. simpl plus.
  assert (Q := gap_step (n + t) 0 ltac:(lra)).
  assert (D (y (n+t)) <= D (y (S (n+t)))).
  { destruct Alg as [_ [A _]]. apply (proj2 (A (S (n+t)))). apply span_S, A. }
  unfold fD in Q. lra.
Qed.

(* the certified gap is a potential in the sense of Outliers.v *)
Lemma gap_potential : potential fD gfD y (fun t x => gap t <= x).
Proof.
  split; [|split].
  - intros t x th Hth Hw. apply Rle_trans with (1 := gap_step t th Hth).
    assert ((1 - th) * gap t <= (1 - th) * x) by (apply Rmult_le_compat_l; lra).
    unfold Gsq, G, g. lra.
  - intros; lra.
  - intros t x Hw. assert (Q := gap_pos t). lra.
Qed.

(* the start value of the dual potential: 1/2|ystar - y_1|^2 <= D(ystar) - L_1 *)
Lemma dual_start : forall ystar, (forall u, D u <= D ystar) ->
  / 2 * ip (sub ystar (y 0%nat)) (sub ystar (y 0%nat)) <= D ystar - D (y 0%nat).
Proof.
  intros ystar Hs.
  assert (S := strong_convexity fD gfD fD_lower ystar (y 0%nat)).
  assert (G0 : ip (gfD ystar) (sub (y 0%nat) ystar) = 0).
  { apply (line_min fD gfD B Blin upp). intro. unfold fD. apply Ropp_le_contravar, Hs. }
  rewrite G0 in S. unfold fD in S.
  replace (ip (sub ystar (y 0%nat)) (sub ystar (y 0%nat))) with
    (ip (sub (y 0%nat) ystar) (sub (y 0%nat) ystar)) by (ips; ring). lra.
Qed.

Variables (e : nat -> H) (k : nat) (P : R).
Hypothesis HP : 1 <= P.
Hypothesis He : orthonormal e k.
Hypothesis Hout : forall u, (forall i, (i < k)%nat -> ip (e i) u = 0) ->
  ip u (B u) <= (P - 1) * ip u u.

Definition E1 (N : nat) : R := exp (- (INR N - 2 * INR k - / 2) / Theta P).

(* (rate) *)
Theorem rate_A : forall N, gap N <= gap 0%nat * E1 N.
Proof.
  intro N. apply (process_rate fD gfD B Blin fD_lower upp e k P HP He Hout y orth_gg orth_y gap gap_pos).
  intros t th Hth _. apply (gap_step t th Hth).
Qed.

(* (ratedual); z0 is any point of the first subspace, so |ystar - z0| may be
   replaced by the distance *)
Theorem ratedual_A : forall ystar, (forall u, D u <= D ystar) -> forall N,
  (forall z0, span gens 1 z0 ->
    D ystar - D (y N) <= (D ystar - D (y 0%nat) + / 2 * ip (sub ystar z0) (sub ystar z0)) * E1 N)
  /\ D ystar - D (y N) <= 2 * (D ystar - D (y 0%nat)) * E1 N.
Proof.
  intros ystar Hs N.
  assert (Hmin : forall u, fD ystar <= fD u) by (intro u; unfold fD; specialize (Hs u); lra).
  assert (I : forall z0, span gens 1 z0 ->
    D ystar - D (y N) <= (D ystar - D (y 0%nat) + / 2 * ip (sub ystar z0) (sub ystar z0)) * E1 N).
  { intros z0 Hz.
    assert (R := process_min fD gfD B Blin fD_lower upp e k P HP He Hout y orth_gg orth_y ystar z0
      Hmin (fun t => orth_span t 0 z0 ltac:(lia) Hz) N).
    unfold fD in R. fold (E1 N) in R.
    replace (D ystar - D (y N)) with (- D (y N) - - D ystar) by ring.
    replace (D ystar - D (y 0%nat)) with (- D (y 0%nat) - - D ystar) by ring. exact R. }
  split; [exact I|].
  apply Rle_trans with (1 := I (y 0%nat) (proj1 (proj1 (proj2 Alg) 0%nat))).
  apply Rmult_le_compat_r; [apply Rlt_le, exp_pos|].
  assert (S := strong_convexity fD gfD fD_lower ystar (y 0%nat)).
  assert (G0 : ip (gfD ystar) (sub (y 0%nat) ystar) = 0)
    by (apply (line_min fD gfD B Blin upp); intro; apply Hmin).
  rewrite G0 in S. unfold fD in S.
  replace (ip (sub ystar (y 0%nat)) (sub ystar (y 0%nat))) with
    (ip (sub (y 0%nat) ystar) (sub (y 0%nat) ystar)) by (ips; ring). lra.
Qed.

(* (ratefree): the first gap does not occur in the bound *)
Theorem ratefree_A : forall ystar, (forall u, D u <= D ystar) -> forall N, (2 * k < N)%nat ->
  gap N <= 2 * (INR k + 1) * P * (D ystar - D (y 0%nat)) * exp (- (INR N - 2 * INR k - 5 / 2) / Theta P).
Proof.
  intros ystar Hs N HN.
  assert (Q := process_free fD gfD B Blin fD_lower upp e k P HP He Hout y orth_gg orth_y gap ystar gap_pos
    gap_step (fun u => Ropp_le_contravar _ _ (Hs u)) N HN).
  unfold fD in Q. replace (D ystar - D (y 0%nat)) with (- D (y 0%nat) - - D ystar) by ring. exact Q.
Qed.

(* number of iterations for a relative accuracy eps *)
Theorem iterations_A : forall N eps, 0 < eps ->
  INR N >= 2 * INR k + / 2 + (sqrt (P / 2) + 1 / 2) * ln (/ eps) -> gap N <= eps * gap 0%nat.
Proof.
  intros N eps He0 HN. assert (G0 := gap_pos 0). destruct (Theta_eq P HP) as [_ T1].
  assert (T2 := Theta_le P HP).
  destruct (Rle_dec 1 eps) as [L|L].
  - assert (Q := gap_mono 0 N). rewrite Nat.add_0_r in Q. nra.
  - apply Rle_trans with (1 := rate_A N). rewrite Rmult_comm. apply Rmult_le_compat_r; [exact G0|].
    unfold E1. rewrite <- (exp_ln eps He0) at 1. rewrite ln_Rinv in HN by exact He0.
    assert (Ln : ln eps < 0) by (rewrite <- ln_1; apply ln_increasing; lra).
    assert (LE : - (INR N - 2 * INR k - / 2) / Theta P <= ln eps).
    { apply Rmult_le_reg_l with (Theta P); [lra|].
      replace (Theta P * (- (INR N - 2 * INR k - / 2) / Theta P)) with (- (INR N - 2 * INR k - / 2)) by (field; lra).
      assert (Theta P * - ln eps <= (sqrt (P/2) + 1/2) * - ln eps) by (apply Rmult_le_compat_r; lra). lra. }
    destruct (Rle_lt_or_eq_dec _ _ LE) as [LT|EQ].
    + apply Rlt_le, exp_increasing. exact LT.
    + rewrite EQ. lra.
Qed.

(* (relgap): number of iterations, W is any bound for D(ystar) - L_1 *)
Theorem relative_A : forall ystar W, (forall u, D u <= D ystar) -> D ystar - D (y 0%nat) <= W ->
  forall N eps, 0 < eps <= 1 ->
  INR N >= 2 * INR k + 5 / 2 + (sqrt (P / 2) + 1 / 2) * ln (2 * (INR k + 1) * P / eps) -> gap N <= eps * W.
Proof.
  intros ystar W Hs HW N eps He0 HN.
  apply (relative_scalar P (D ystar - D (y 0%nat)) W (gap N) k N eps HP); [|exact He0|exact HN|exact (ratefree_A ystar Hs N)].
  specialize (Hs (y 0%nat)). lra.
Qed.

(* D(ystar) - L_1 <= min F - inf r; xm zero minimizes r over C *)
Lemma first_dual_gap : forall ystar x, C x -> D ystar - D (y 0%nat) <= F x - r (xm zero).
Proof.
  intros ystar x Cx. assert (Q := weak_duality x ystar Cx).
  assert (Q0 := proj2 (proj1 (proj2 Alg) 0%nat) zero (span_zero _ _)).
  assert (E : D zero = r (xm zero)).
  { unfold D. rewrite (ip_sym _ (Ks zero)), <- Kadj. ips. ring. }
  lra.
Qed.

(* everything together, under the upper bound that (A) provides *)
Theorem main_upp : forall N : nat,
  (forall x, C x -> F (xh N) - F x <= gap N) /\
  gap N <= gap 0%nat * exp (- (INR N - 2 * INR k - / 2) / Theta P) /\
  (forall eps, 0 < eps ->
     INR N >= 2 * INR k + / 2 + (sqrt (P / 2) + 1 / 2) * ln (/ eps) -> gap N <= eps * gap 0%nat) /\
  (forall ystar, (forall u, D u <= D ystar) ->
     (forall z0, span gens 1 z0 ->
       D ystar - D (y N) <= (D ystar - D (y 0%nat) + / 2 * ip (sub ystar z0) (sub ystar z0))
         * exp (- (INR N - 2 * INR k - / 2) / Theta P)) /\
     D ystar - D (y N) <= 2 * (D ystar - D (y 0%nat)) * exp (- (INR N - 2 * INR k - / 2) / Theta P) /\
     ((2 * k < N)%nat -> gap N <=
        2 * (INR k + 1) * P * (D ystar - D (y 0%nat)) * exp (- (INR N - 2 * INR k - 5 / 2) / Theta P)) /\
     (forall x, C x -> D ystar - D (y 0%nat) <= F x - r (xm zero)) /\
     (forall x eps, C x -> 0 < eps <= 1 ->
        INR N >= 2 * INR k + 5 / 2 + (sqrt (P / 2) + 1 / 2) * ln (2 * (INR k + 1) * P / eps) ->
        gap N <= eps * (F x - r (xm zero)))).
Proof.
  intro N. split.
  { intros x Cx. assert (Q := weak_duality x (y N) Cx). unfold gap. lra. }
  split; [exact (rate_A N)|]. split; [exact (iterations_A N)|].
  intros ystar Hs. destruct (ratedual_A ystar Hs N) as [R1 R2].
  split; [exact R1|]. split; [exact R2|]. split; [exact (ratefree_A ystar Hs N)|].
  split; [intros x Cx; exact (first_dual_gap ystar x Cx)|].
  intros x eps Cx He0 HN. exact (relative_A ystar _ Hs (first_dual_gap ystar x Cx) N eps He0 HN).
Qed.
End Composite.

(* psi(y) = r^*(-K^* y) *)
Definition psi_dual {X H : IPS} (r : X -> R) (Ks : H -> X) (xm : H -> X) (y : H) : R :=
  - (r (xm y) + ip (Ks y) (xm y)).

Section AssumptionA.
Context {X H : IPS}.
Variables (C : X -> Prop) (r : X -> R) (K : X -> H) (Ks : H -> X) (b : H) (xm : H -> X).
Hypothesis Klin : linop K.
Hypothesis Kadj : adjoint K Ks.
Hypothesis Hxm : model_minimizer C r Ks xm.
Variables (gpsi B : H -> H).
Hypothesis Dpsi : has_gradient (psi_dual r Ks xm) gpsi.
Hypothesis Blin : linear B.
Hypothesis Bsym : symmetric B.
Hypothesis HA : convex (fun u => / 2 * ip u (B u) - psi_dual r Ks xm u).

(* grad psi(y) = - K x(y) *)
Lemma grad_psi : forall y h, ip (gpsi y) h = - ip (K (xm y)) h.
Proof.
  assert (Sub : forall y z, psi_dual r Ks xm z >= psi_dual r Ks xm y - ip (K (xm y)) (sub z y)).
  { intros y z. unfold psi_dual. assert (Q := proj2 (Hxm z) (xm y) (proj1 (Hxm y))).
    rewrite (ip_sym _ (Ks z) (xm y)), <- Kadj in Q. rewrite (ip_sym _ (Ks y) (xm y)), <- Kadj. ips. lra. }
  assert (One : forall y h, - ip (K (xm y)) h <= ip (gpsi y) h).
  { intros y h. assert (D1 := derivable_pt_lim_opp _ _ _ (Dpsi y h)).
    assert (S := slope_le _ _ (ip (K (xm y)) h) 0 D1).
    assert (- ip (gpsi y) h <= ip (K (xm y)) h); [|lra].
    apply S. intros s Hs. unfold opp_fct. rewrite line_point_0.
    assert (Q := Sub y (add y (smul s h))). revert Q. ips. lra. }
  intros y h. apply Rle_antisym; [|apply One].
  assert (Q := One y (smul (-1) h)). revert Q. ips. lra.
Qed.

Lemma upper_of_A : upper_bound (fD r Ks b xm) (gfD K b xm) B.
Proof.
  intros y z. unfold psi_of, fD, D.
  set (f1 := fun u => psi_dual r Ks xm u + / 2 * ip u u).
  set (g1 := fun u => add (gpsi u) u).
  assert (Df : has_gradient f1 g1).
  { intros u h. unfold f1, g1. rewrite ip_add.
    apply (derivable_pt_lim_plus (fun s => psi_dual r Ks xm (add u (smul s h)))
      (fun s => / 2 * ip (add u (smul s h)) (add u (smul s h)))); [apply Dpsi|].
    intros eps Heps. assert (Dp : 0 < eps / (ip h h + 1)).
    { assert (Z := ip_pos _ h). apply Rmult_lt_0_compat; [lra|apply Rinv_0_lt_compat; lra]. }
    exists (mkposreal _ Dp). intros s Hs Hd. simpl in Hd. rewrite Rplus_0_l, line_point_0.
    assert (Z := ip_pos _ h).
    replace ((/ 2 * ip (add u (smul s h)) (add u (smul s h)) - / 2 * ip u u) / s - ip u h)
      with (s * (/ 2 * ip h h)) by (ips; rewrite (ip_sym _ h u); field; exact Hs).
    rewrite Rabs_mult, (Rabs_right (/ 2 * ip h h)) by lra.
    apply Rmult_lt_compat_r with (r := ip h h + 1) in Hd; [|lra].
    replace (eps / (ip h h + 1) * (ip h h + 1)) with eps in Hd by (field; lra).
    assert (Rabs s * (/ 2 * ip h h) <= Rabs s * (ip h h + 1)) by (apply Rmult_le_compat_l; [apply Rabs_pos|lra]).
    lra. }
  set (A := fun u => add u (B u)).
  assert (Al : linear A).
  { destruct Blin as [L1 L2]. unfold A. split; intros; [rewrite L1|rewrite L2]; apply vext; ips; ring. }
  assert (As : symmetric A).
  { intros u w. unfold A. ips. rewrite Bsym. ring. }
  assert (C2 : convex (fun u => / 2 * ip u (A u) - f1 u)).
  { intros u w s Hs. assert (Q := HA u w s Hs). cbv beta in Q. unfold f1, A.
    rewrite !ip_add_r. lra. }
  assert (U := upper_of_convex f1 g1 A Df Al As C2 y z). cbv beta in U.
  assert (EB : sub (A (sub z y)) (sub z y) = B (sub z y)) by (unfold A; apply vext; ips; ring).
  rewrite EB in U. unfold psi_of, f1, g1 in U.
  replace (ip (sub (add (gpsi y) y) y) (sub z y)) with (ip (gpsi y) (sub z y)) in U by (ips; ring).
  rewrite grad_psi in U. unfold psi_dual in U.
  replace (ip (sub (gfD K b xm y) y) (sub z y)) with (- ip (K (xm y)) (sub z y) + ip z b - ip y b).
  - lra.
  - unfold gfD, gradD. assert (S1 := ip_sym _ b z). assert (S2 := ip_sym _ b y). ips. lra.
Qed.
End AssumptionA.

(* ------------------------------------------------------------------ *)
(* Theorem main with the first bound of E_k, under assumption (A):      *)
(* psi differentiable, B self-adjoint and positive semidefinite,        *)
(* 1/2<., B .> - psi convex, A = I + B, r convex                        *)
(* ------------------------------------------------------------------ *)
Theorem main_A :
  forall (X H : IPS) (C : X -> Prop) (r : X -> R) (K : X -> H) (Ks : H -> X) (b : H)
         (xm : H -> X) (xh : nat -> X) (y : nat -> H) (gpsi B : H -> H)
         (e : nat -> H) (k : nat) (P : R),
  linop K -> adjoint K Ks -> strongly_convex_on C r 0 ->
  model_minimizer C r Ks xm ->
  has_gradient (psi_dual r Ks xm) gpsi ->
  linear B -> symmetric B -> (forall u, 0 <= ip u (B u)) ->
  convex (fun u => / 2 * ip u (B u) - psi_dual r Ks xm u) ->
  algorithm C r K Ks b xm xh y ->
  1 <= P -> orthonormal e k ->
  (forall u, (forall i, (i < k)%nat -> ip (e i) u = 0) -> ip u (add u (B u)) <= P * ip u u) ->
  forall N : nat,
  let g := gap r K Ks b xm xh y in
  let Dd := D r Ks b xm in
  let En := exp (- (INR N - 2 * INR k - / 2) / Theta P) in
  (forall x, C x -> F r K b (xh N) - F r K b x <= g N) /\
  g N <= g 0%nat * En /\
  (forall eps, 0 < eps ->
     INR N >= 2 * INR k + / 2 + (sqrt (P / 2) + 1 / 2) * ln (/ eps) -> g N <= eps * g 0%nat) /\
  (forall ystar, (forall u, Dd u <= Dd ystar) ->
     (forall z0, span (gens K b xm xh y) 1 z0 ->
       Dd ystar - Dd (y N) <= (Dd ystar - Dd (y 0%nat) + / 2 * ip (sub ystar z0) (sub ystar z0)) * En) /\
     Dd ystar - Dd (y N) <= 2 * (Dd ystar - Dd (y 0%nat)) * En /\
     ((2 * k < N)%nat -> g N <=
        2 * (INR k + 1) * P * (Dd ystar - Dd (y 0%nat)) * exp (- (INR N - 2 * INR k - 5 / 2) / Theta P)) /\
     (forall x, C x -> Dd ystar - Dd (y 0%nat) <= F r K b x - r (xm zero)) /\
     (forall x eps, C x -> 0 < eps <= 1 ->
        INR N >= 2 * INR k + 5 / 2 + (sqrt (P / 2) + 1 / 2) * ln (2 * (INR k + 1) * P / eps) ->
        g N <= eps * (F r K b x - r (xm zero)))).
Proof.
  intros X H C r K Ks b xm xh y gpsi B e k P Kl Ka Sc0 Hx Dp Bl Bs _ HA Al HP He Hout N g Dd En.
  assert (upp := upper_of_A C r K Ks b xm Ka Hx gpsi B Dp Bl Bs HA).
  assert (Ho : forall u, (forall i, (i < k)%nat -> ip (e i) u = 0) -> ip u (B u) <= (P - 1) * ip u u).
  { intros u Hu. assert (Q := Hout u Hu). rewrite ip_add_r in Q. lra. }
  exact (main_upp C r K Ks b xm Kl Ka Hx xh y Al Sc0 B Bl upp e k P HP He Ho N).
Qed.

(* ------------------------------------------------------------------ *)
(* The same for mu-strongly convex r, where B = (1/mu) K K^* and (A) is *)
(* proved and not assumed                                               *)
(* ------------------------------------------------------------------ *)
Theorem main_strongly_convex :
  forall (X H : IPS) (C : X -> Prop) (r : X -> R) (K : X -> H) (Ks : H -> X) (b : H)
         (xm : H -> X) (mu : R) (xh : nat -> X) (y : nat -> H)
         (e : nat -> H) (k : nat) (P : R),
  linop K -> adjoint K Ks ->
  0 < mu -> strongly_convex_on C r mu ->
  model_minimizer C r Ks xm ->
  algorithm C r K Ks b xm xh y ->
  1 <= P -> orthonormal e k ->
  (forall u, (forall i, (i < k)%nat -> ip (e i) u = 0) ->
     ip u u + / mu * ip (Ks u) (Ks u) <= P * ip u u) ->
  forall N : nat,
  let g := gap r K Ks b xm xh y in
  let Dd := D r Ks b xm in
  let En := exp (- (INR N - 2 * INR k - / 2) / Theta P) in
  (forall x, C x -> F r K b (xh N) - F r K b x <= g N) /\
  g N <= g 0%nat * En /\
  (forall eps, 0 < eps ->
     INR N >= 2 * INR k + / 2 + (sqrt (P / 2) + 1 / 2) * ln (/ eps) -> g N <= eps * g 0%nat) /\
  (forall ystar, (forall u, Dd u <= Dd ystar) ->
     (forall z0, span (gens K b xm xh y) 1 z0 ->
       Dd ystar - Dd (y N) <= (Dd ystar - Dd (y 0%nat) + / 2 * ip (sub ystar z0) (sub ystar z0)) * En) /\
     Dd ystar - Dd (y N) <= 2 * (Dd ystar - Dd (y 0%nat)) * En /\
     ((2 * k < N)%nat -> g N <=
        2 * (INR k + 1) * P * (Dd ystar - Dd (y 0%nat)) * exp (- (INR N - 2 * INR k - 5 / 2) / Theta P)) /\
     (forall x, C x -> Dd ystar - Dd (y 0%nat) <= F r K b x - r (xm zero)) /\
     (forall x eps, C x -> 0 < eps <= 1 ->
        INR N >= 2 * INR k + 5 / 2 + (sqrt (P / 2) + 1 / 2) * ln (2 * (INR k + 1) * P / eps) ->
        g N <= eps * (F r K b x - r (xm zero)))).
Proof.
  intros X H C r K Ks b xm mu xh y e k P Kl Ka Hmu Sc Hx Al HP He Hout N g Dd En.
  assert (Sc0 := sc_weaken X C r mu ltac:(lra) Sc).
  set (B := fun u => smul (/ mu) (K (Ks u))).
  assert (Bl : linear B) by (apply B_linear; assumption).
  assert (upp : upper_bound (fD r Ks b xm) (gfD K b xm) B) by (eapply fD_upper; eauto).
  assert (Ho : forall u, (forall i, (i < k)%nat -> ip (e i) u = 0) -> ip u (B u) <= (P - 1) * ip u u).
  { intros u Hu. assert (Q := Hout u Hu). unfold B. rewrite ip_smul_r, (ip_sym _ u), Ka. lra. }
  exact (main_upp C r K Ks b xm Kl Ka Hx xh y Al Sc0 B Bl upp e k P HP He Ho N).
Qed.

(* gradD is indeed the gradient of D *)
Theorem gradD_gradient :
  forall (X H : IPS) (C : X -> Prop) (r : X -> R) (K : X -> H) (Ks : H -> X) (b : H)
         (xm : H -> X) (mu : R),
  linop K -> adjoint K Ks -> 0 < mu -> strongly_convex_on C r mu ->
  model_minimizer C r Ks xm -> has_gradient (D r Ks b xm) (gradD K b xm).
Proof.
  intros X H C r K Ks b xm mu Kl Ka Hmu Sc Hx y h.
  assert (Q : has_gradient (fD r Ks b xm) (gfD K b xm)).
  { apply (bounds_gradient H _ _ (fun u => smul (/ mu) (K (Ks u)))).
    - apply B_linear; assumption.
    - eapply fD_lower; eauto.
    - eapply fD_upper; eauto. }
  assert (Q1 := derivable_pt_lim_opp _ _ _ (Q y h)). unfold opp_fct, fD in Q1.
  replace (ip (gradD K b xm y) h) with (- ip (gfD K b xm y) h) by (unfold gfD; ips; ring).
  intros eps Heps. destruct (Q1 eps Heps) as [d Hd]. exists d. intros s Hs1 Hs2.
  specialize (Hd s Hs1 Hs2). rewrite !Ropp_involutive in Hd. exact Hd.
Qed.

Print Assumptions main_A.
Print Assumptions main_strongly_convex.
