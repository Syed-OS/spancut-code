(* ==================================================================
   Recycling: Proposition warm (given start space) and Corollary seq
   (sequences of problems with the same G).

   Main results
     warm_strongly_convex, warm_A    Proposition warm: 2k is replaced by
                                     2 sum_i |e_i - z_i|^2, z_i in S_1
     sequences                       Corollary seq

   The index t stands for t+1 of the paper.
   ================================================================== *)
Require Import Reals Lra Lia Psatz.
Require Import Outliers Gap Spectrum Memory.
Open Scope R_scope.

(* Algorithm 1 with full memory, started with any finite dimensional space
   Sp 0 that contains the first residual *)
Definition memory_from {X H : IPS} (C : X -> Prop) (r : X -> R) (K : X -> H) (Ks : H -> X) (b : H)
    (xm : H -> X) (xh : nat -> X) (y : nat -> H) (Sp : nat -> H -> Prop) : Prop :=
  C (xh 0%nat) /\
  (exists u n, fin_dim (Sp 0%nat) u n) /\ Sp 0%nat (sub (K (xh 0%nat)) b) /\
  (forall t, Sp t (y t) /\ forall u, Sp t u -> D r Ks b xm u <= D r Ks b xm (y t)) /\
  (forall t, exists s, 0 <= s <= 1 /\ xh (S t) = segment (xh t) (xm (y t)) s /\
    forall s', 0 <= s' <= 1 -> F r K b (xh (S t)) <= F r K b (segment (xh t) (xm (y t)) s')) /\
  (forall t u, Sp (S t) u <-> Splus (Sp t) (gradD K b xm (y t)) u).

Lemma splus_fin : forall (H : IPS) (S : H -> Prop) u n (w : H), fin_dim S u n ->
  fin_dim (Splus S w) (app u n (fun _ => w)) (n + 1).
Proof.
  intros H S u n w E x. split.
  - intros [s [c [Hs ->]]]. apply span_add; [apply span_app_l, E, Hs|]. apply span_smul, span_app_r.
    exact (span_last (fun _ : nat => w) 0).
  - intro Hx. destruct (span_app_inv _ _ _ _ _ Hx) as [s [z [Hs [[c Hz] ->]]]]. simpl in Hz.
    exists s, (c 0%nat). split; [apply E, Hs|]. rewrite Hz. apply vext. ips. ring.
Qed.

(* a larger space has a larger trace *)
Lemma tr_mono : forall (H : IPS) (e : nat -> H) k u n u' n', (forall x, span u' n' x -> span u n x) ->
  tr e k u' n' <= tr e k u n.
Proof.
  intros H e k u n u' n' Sub. rewrite !tr_rr. apply rsum_le. intros i _.
  set (p := pr u' n' (e i)). set (p2 := pr u n (e i)).
  assert (O1 := span_pr_orth u n (e i) p (Sub _ (pr_span u' n' (e i)))).
  assert (O2 := span_pr_orth u' n' (e i) p (pr_span u' n' (e i))).
  assert (S1 := rr_sq u' n' (e i)). assert (S2 := rr_sq u n (e i)). fold p in O2, S1. fold p2 in O1, S2.
  assert (Z := ip_pos _ (sub p2 p)). assert (Sy := ip_sym _ p p2). revert O1 O2 Z. ips. lra.
Qed.

Section From.
Context {X H : IPS}.
Variables (C : X -> Prop) (r : X -> R) (K : X -> H) (Ks : H -> X) (b : H) (xm : H -> X).
Hypothesis Klin : linop K.
Hypothesis Kadj : adjoint K Ks.
Hypothesis Hxm : model_minimizer C r Ks xm.
Hypothesis Sc0 : strongly_convex_on C r 0.
Variable B : H -> H.
Hypothesis Blin : linear B.
Hypothesis upp : upper_bound (fD r Ks b xm) (gfD K b xm) B.
Variables (xh : nat -> X) (y : nat -> H) (Sp : nat -> H -> Prop).
Hypothesis Alg : memory_from C r K Ks b xm xh y Sp.

Let gr := gfD K b xm.
Let fd := fD r Ks b xm.
Let low : lower_bound fd gr := fD_lower C r K Ks b xm Kadj Hxm.

Lemma fr_fin : forall t, exists u n, fin_dim (Sp t) u n.
Proof.
  destruct Alg as [_ [F0 [_ [_ [_ Up]]]]]. induction t; [exact F0|]. destruct IHt as [u [n E]].
  exists (app u n (fun _ => gradD K b xm (y t))), (n + 1)%nat. intro x. rewrite Up. apply splus_fin, E.
Qed.

Lemma fr_mono : forall t u, Sp t u -> Sp (S t) u.
Proof. intros t u Hu. apply Alg. exists u, 0. split; [exact Hu|]. apply vext. ips. ring. Qed.

Lemma fr_mono_le : forall t s u, (t <= s)%nat -> Sp t u -> Sp s u.
Proof. intros t s u L Hu. induction L; [exact Hu|]. apply fr_mono, IHL. Qed.

Lemma fr_grad : forall t, Sp (S t) (gradD K b xm (y t)).
Proof.
  intro t. destruct (fr_fin t) as [u [n E]]. apply Alg. exists zero, 1.
  split; [apply E, span_zero|]. apply vext. ips. ring.
Qed.

Lemma fr_res : forall t, Sp t (resid K b xh t).
Proof.
  destruct Alg as [_ [_ [R0 [Du [Pr Up]]]]]. induction t; [exact R0|].
  apply Up. destruct (Pr t) as [s [_ [E1 _]]]. destruct (fr_fin t) as [u [n E]].
  exists (add (smul (1 - s) (resid K b xh t)) (smul s (y t))), s. split.
  - apply E, span_add; apply span_smul, E; [exact IHt|apply Du].
  - unfold resid, gradD. rewrite E1. unfold segment. rewrite (proj1 Klin), !(proj2 Klin). apply vext. ips. ring.
Qed.

Lemma fr_keep : forall t, keeps K b xm xh y Sp t.
Proof.
  intro t. split; [|split]; [|apply fr_grad|apply fr_res]. apply fr_mono, Alg.
Qed.

Lemma fr_inside : forall t u, Sp (S t) u -> Splus (Sp t) (gradD K b xm (y t)) u.
Proof. intros t u Hu. apply Alg, Hu. Qed.

Variables (e : nat -> H) (k : nat).

Lemma fr_discard : forall t x, Splus (Sp t) (gradD K b xm (y t)) x ->
  (forall s, Sp (S t) s -> ip s x = 0) -> en e k x <= 0 * ip x x.
Proof.
  intros t z Hz Oz. assert (Z : z = zero) by (apply ip_def, Oz, Alg, Hz). rewrite Z. right.
  unfold en. rewrite rsum_zero; [ring|]. intros. rewrite ip_zero_r. ring.
Qed.

Let aa := a gr e k y.
Let vv := vs gr e k y.

(* the vectors v_{t+1} of the first n iterations raise the trace *)
Lemma fr_trace : forall n u0 n0 u m, fin_dim (Sp 0%nat) u0 n0 -> fin_dim (Sp n) u m ->
  rsum aa n <= tr e k u m - tr e k u0 n0.
Proof.
  intros n u0 n0 u m E0 E.
  assert (Q := chain_Q r K Ks b xm B Blin upp y Sp fr_fin (fun t => proj1 (proj2 (proj2 (proj2 Alg))) t) e k 0 (Rle_refl 0)
    fr_inside fr_discard n u0 n0 u m E0 E). unfold Qd in Q. unfold aa, gr. lra.
Qed.

Lemma fr_orth : forall t s u, (t <= s)%nat -> Sp t u -> ip (gr (y s)) u = 0.
Proof.
  intros t s u L Hu.
  apply (orth_Sp r K Ks b xm B Blin upp y Sp fr_fin (fun t => proj1 (proj2 (proj2 (proj2 Alg))) t) s u).
  apply (fr_mono_le t s u L Hu).
Qed.

Lemma fr_Oy : forall t j, (j <= t)%nat -> ip (gr (y t)) (y j) = 0.
Proof. intros t j L. apply (fr_orth j t _ L). apply Alg. Qed.
Lemma fr_Ogg : forall t j, (j < t)%nat -> ip (gr (y t)) (gr (y j)) = 0.
Proof.
  intros t j L. unfold gr at 2, gfD. rewrite ip_smul_r, (fr_orth (S j) t _ L (fr_grad j)). ring.
Qed.

Variable P : R.
Hypothesis HP : 1 <= P.
Hypothesis He : orthonormal e k.
Hypothesis Hout : forall u, (forall i, (i < k)%nat -> ip (e i) u = 0) ->
  ip u (B u) <= (P - 1) * ip u u.

(* rate for every potential, from a lower bound of the sum of varsigma_t *)
Lemma fr_potential : forall W x N sg, potential fd gr y W -> W 0%nat x -> sg <= rsum vv N ->
  W N (x * exp (- (sg - / 2) / Theta P)).
Proof.
  intros W x N sg [W1 [W2 W3]] H0 Hs. set (th := theta P vv).
  assert (Hth : forall t, 0 <= th t <= 1) by (intro t; apply theta_range; [exact HP|apply vs_range]).
  set (gam := fix gam t := match t with O => x
     | S j => (1 - th j) * gam j + / 2 * (th j * th j) * G gr y j - (fd (y j) - fd (y (S j))) end).
  assert (Wg : forall t, W t (gam t)) by (induction t; [exact H0|apply (W1 t (gam t) (th t) (Hth t) IHt)]).
  assert (Gp : forall t, 0 <= gam t) by (intro t; apply (W3 t), Wg).
  assert (R := recursion P vv gam (G gr y) (fun t => fd (y t)) HP (vs_range gr e k y) (G_pos gr y) Gp
     (twograd fd gr B Blin low upp e k P HP He Hout y fr_Ogg fr_Oy) (fun t => Rle_refl _) N).
  apply (W2 N (gam N)); [apply Wg|]. apply Rle_trans with (1 := R). change (gam 0%nat) with x.
  apply Rmult_le_compat_l; [exact (Gp 0%nat)|]. destruct (Theta_eq P HP) as [_ T1].
  assert (LE : - (rsum vv N - / 2) / Theta P <= - (sg - / 2) / Theta P).
  { apply Rmult_le_compat_r; [apply Rlt_le, Rinv_0_lt_compat; lra|lra]. }
  destruct (Rle_lt_or_eq_dec _ _ LE) as [LT|EQ]; [apply Rlt_le, exp_increasing; exact LT|rewrite EQ; lra].
Qed.

Lemma fr_sum : forall z : nat -> H, (forall i, (i < k)%nat -> Sp 0%nat (z i)) -> forall N,
  INR N - 2 * rsum (fun i => ip (sub (e i) (z i)) (sub (e i) (z i))) k <= rsum vv N.
Proof.
  intros z Hz N. destruct (fr_fin 0) as [u0 [n0 E0]].
  set (dd := rsum (fun i => ip (sub (e i) (z i)) (sub (e i) (z i))) k).
  assert (Ds : INR k - tr e k u0 n0 <= dd).
  { rewrite tr_rr. rewrite <- (Rmult_1_r (INR k)), <- rsum_const.
    assert (Q : rsum (fun _ => 1) k <= rsum (fun i => ip (sub (e i) (z i)) (sub (e i) (z i)) + rr u0 n0 (e i)) k).
    { apply rsum_le. intros i Hi. assert (E1 : ip (e i) (e i) = 1) by (rewrite (He i i Hi Hi), Nat.eqb_refl; reflexivity).
      assert (Sz : span u0 n0 (z i)) by (apply E0, Hz, Hi).
      assert (O := span_pr_orth u0 n0 (e i) (z i) Sz). assert (Sq := rr_sq u0 n0 (e i)).
      assert (Ps := ip_pos _ (sub (pr u0 n0 (e i)) (z i))).
      assert (Sy := ip_sym _ (e i) (z i)). assert (Sy2 := ip_sym _ (z i) (pr u0 n0 (e i))).
      revert O Ps. ips. rewrite E1. lra. }
    rewrite rsum_add in Q. unfold dd. lra. }
  assert (Sa : forall n, rsum aa n <= dd).
  { intro n. destruct (fr_fin n) as [u [m E]]. assert (Q := fr_trace n u0 n0 u m E0 E).
    assert (T := tr_le e k u m He). lra. }
  assert (Q := vv_sum K b xm y e k N). fold gr aa vv in Q.
  assert (A1 := Sa N). assert (A2 := Sa (S N)). lra.
Qed.

(* Proposition warm: certified gap and dual error *)
Theorem warm_rate : forall z : nat -> H, (forall i, (i < k)%nat -> Sp 0%nat (z i)) -> forall N,
  let En := exp (- (INR N - 2 * rsum (fun i => ip (sub (e i) (z i)) (sub (e i) (z i))) k - / 2) / Theta P) in
  let Dd := D r Ks b xm in
  gap r K Ks b xm xh y N <= gap r K Ks b xm xh y 0 * En /\
  (forall ystar, (forall u, Dd u <= Dd ystar) ->
     (forall z0, Sp 0%nat z0 ->
       Dd ystar - Dd (y N) <= (Dd ystar - Dd (y 0%nat) + / 2 * ip (sub ystar z0) (sub ystar z0)) * En) /\
     Dd ystar - Dd (y N) <= 2 * (Dd ystar - Dd (y 0%nat)) * En).
Proof.
  intros z Hz N En Dd. assert (Sm := fr_sum z Hz N).
  assert (Alg' := Alg). destruct Alg' as [C0 [_ [R0 [Du [Pr _]]]]].
  split.
  - apply (lm_rate C r K Ks b xm Klin Kadj Hxm Sc0 B Blin upp xh y Sp C0 R0 fr_fin Du Pr fr_keep e k P HP He Hout N _ Sm).
  - intros ystar Hs.
    assert (Hmin : forall u, fd ystar <= fd u) by (intro u; unfold fd, fD; specialize (Hs u); unfold Dd in Hs; lra).
    assert (I : forall z0, Sp 0%nat z0 ->
      Dd ystar - Dd (y N) <= (Dd ystar - Dd (y 0%nat) + / 2 * ip (sub ystar z0) (sub ystar z0)) * En).
    { intros z0 Hz0.
      assert (R := potential_transfer fd gr low y fr_Ogg fr_Oy ystar z0 Hmin
        (fun t => fr_orth 0 t z0 (Nat.le_0_l t) Hz0) N En
        (fun W x PW W0 => fr_potential W x N _ PW W0 Sm)).
      unfold fd, fD in R. fold Dd in R.
      replace (Dd ystar - Dd (y N)) with (- Dd (y N) - - Dd ystar) by ring.
      replace (Dd ystar - Dd (y 0%nat)) with (- Dd (y 0%nat) - - Dd ystar) by ring. exact R. }
    split; [exact I|].
    apply Rle_trans with (1 := I (y 0%nat) (proj1 (Du 0%nat))).
    apply Rmult_le_compat_r; [apply Rlt_le, exp_pos|].
    assert (Q := strong_convexity fd gr low ystar (y 0%nat)).
    assert (G0 : ip (gr ystar) (sub (y 0%nat) ystar) = 0)
      by (apply (line_min fd gr B Blin upp); intro; apply Hmin).
    rewrite G0 in Q. unfold fd, fD in Q. fold Dd in Q.
    replace (ip (sub ystar (y 0%nat)) (sub ystar (y 0%nat))) with
      (ip (sub (y 0%nat) ystar) (sub (y 0%nat) ystar)) by (ips; ring). lra.
Qed.

(* Corollary seq, one problem: if iteration n of the paper (n >= 2 is the
   index S (S t) here) is reached, i.e. the test in the iteration before it
   failed, the trace has risen *)
Lemma problem_cost : forall eps It u0 n0 u m, 0 < eps ->
  (forall t, It = S (S t) -> eps < F r K b (xh (S t)) - D r Ks b xm (y t)) ->
  fin_dim (Sp 0%nat) u0 n0 -> fin_dim (Sp (It - 1)%nat) u m ->
  Rmax 0 (INR It - 5 / 2) <=
    2 * (tr e k u m - tr e k u0 n0) + Theta P * Rmax 0 (ln (gap r K Ks b xm xh y 0 / eps)).
Proof.
  intros eps It u0 n0 u m Heps Stop E0 E.
  assert (T0 := fr_trace (It - 1) u0 n0 u m E0 E).
  assert (A0 : 0 <= rsum aa (It - 1)) by (apply rsum_nonneg; intros; apply a_pos).
  destruct (Theta_eq P HP) as [_ T1].
  assert (M0 := Rmax_l 0 (ln (gap r K Ks b xm xh y 0 / eps))).
  assert (M1 := Rmax_r 0 (ln (gap r K Ks b xm xh y 0 / eps))).
  set (L := Rmax 0 (ln (gap r K Ks b xm xh y 0 / eps))) in *.
  assert (TL : 0 <= Theta P * L) by (apply Rmult_le_pos; lra).
  destruct It as [|[|t]].
  - rewrite Rmax_left by (simpl; lra). lra.
  - rewrite Rmax_left by (simpl; lra). lra.
  - replace (S (S t) - 1)%nat with (S t) in * by lia. assert (Q := Stop t eq_refl).
    assert (Alg' := Alg). destruct Alg' as [C0 [_ [R0 [Du [Pr _]]]]].
    assert (Q1 : eps < gap r K Ks b xm xh y t).
    { apply Rlt_le_trans with (1 := Q). unfold gap. apply Rplus_le_compat_r.
      destruct (Pr t) as [s [_ [_ Ms]]]. assert (M := Ms 0 ltac:(lra)).
      replace (segment (xh t) (xm (y t)) 0) with (xh t) in M by (unfold segment; apply vext; ips; ring). exact M. }
    assert (Rt := lm_rate C r K Ks b xm Klin Kadj Hxm Sc0 B Blin upp xh y Sp C0 R0 fr_fin Du Pr fr_keep e k P HP He Hout t _ (Rle_refl _)).
    fold gr vv in Rt. set (g0 := gap r K Ks b xm xh y 0) in *.
    assert (Ep := exp_pos (- (rsum vv t - / 2) / Theta P)).
    assert (g0p : 0 < g0).
    { destruct (Rlt_le_dec 0 g0) as [Z|Z]; [exact Z|exfalso].
      assert (g0 * exp (- (rsum vv t - / 2) / Theta P) <= 0 * exp (- (rsum vv t - / 2) / Theta P))
        by (apply Rmult_le_compat_r; lra). lra. }
    assert (Lg : ln eps < ln g0 + - (rsum vv t - / 2) / Theta P).
    { rewrite <- (ln_exp (- (rsum vv t - / 2) / Theta P)), <- ln_mult by assumption.
      apply ln_increasing; [exact Heps|]. lra. }
    assert (Ld : ln (g0 / eps) = ln g0 - ln eps).
    { unfold Rdiv. rewrite ln_mult, ln_Rinv by (try apply Rinv_0_lt_compat; assumption). ring. }
    assert (Sv : rsum vv t - / 2 <= Theta P * L).
    { apply Rle_trans with (Theta P * (ln g0 - ln eps)).
      - apply Rmult_lt_compat_l with (r := Theta P) in Lg; [|lra].
        replace (Theta P * (ln g0 + - (rsum vv t - / 2) / Theta P)) with (Theta P * ln g0 - (rsum vv t - / 2)) in Lg
          by (field; lra). lra.
      - apply Rmult_le_compat_l; lra. }
    assert (Vs := vv_sum K b xm y e k t). fold gr aa vv in Vs.
    assert (At : 0 <= aa t) by apply a_pos. simpl rsum in T0, Vs, A0.
    apply Rmax_lub; [lra|]. rewrite !S_INR. lra.
Qed.
End From.

(* Proposition warm for mu-strongly convex r; the e_i need not be
   eigenvectors *)
Theorem warm_strongly_convex :
  forall (X H : IPS) (C : X -> Prop) (r : X -> R) (K : X -> H) (Ks : H -> X) (b : H)
         (xm : H -> X) (mu : R) (xh : nat -> X) (y : nat -> H) (Sp : nat -> H -> Prop)
         (e z : nat -> H) (k : nat) (P : R),
  linop K -> adjoint K Ks -> 0 < mu -> strongly_convex_on C r mu ->
  model_minimizer C r Ks xm ->
  memory_from C r K Ks b xm xh y Sp ->
  1 <= P -> orthonormal e k ->
  (forall u, (forall i, (i < k)%nat -> ip (e i) u = 0) -> ip u u + / mu * ip u (K (Ks u)) <= P * ip u u) ->
  (forall i, (i < k)%nat -> Sp 0%nat (z i)) ->
  forall N,
  let g := gap r K Ks b xm xh y in
  let Dd := D r Ks b xm in
  let En := exp (- (INR N - 2 * rsum (fun i => ip (sub (e i) (z i)) (sub (e i) (z i))) k - / 2) / Theta P) in
  g N <= g 0%nat * En /\
  (forall ystar, (forall u, Dd u <= Dd ystar) ->
     (forall z0, Sp 0%nat z0 ->
       Dd ystar - Dd (y N) <= (Dd ystar - Dd (y 0%nat) + / 2 * ip (sub ystar z0) (sub ystar z0)) * En) /\
     Dd ystar - Dd (y N) <= 2 * (Dd ystar - Dd (y 0%nat)) * En).
Proof.
  intros X H C r K Ks b xm mu xh y Sp e z k P Kl Ka Hmu Sc Hx Al HP He Ho Hz N.
  apply (warm_rate C r K Ks b xm Kl Ka Hx (sc_weaken X C r mu (Rlt_le _ _ Hmu) Sc) (fun u => smul (/ mu) (K (Ks u)))
    ltac:(apply B_linear; assumption) (fD_upper C r K Ks b xm Ka Hx mu Hmu Sc) xh y Sp Al e k P HP He); [|exact Hz].
  intros u Hu. rewrite ip_smul_r. assert (Q := Ho u Hu). lra.
Qed.

(* Proposition warm under assumption (A) *)
Theorem warm_A :
  forall (X H : IPS) (C : X -> Prop) (r : X -> R) (K : X -> H) (Ks : H -> X) (b : H)
         (xm : H -> X) (xh : nat -> X) (y : nat -> H) (Sp : nat -> H -> Prop) (gpsi B : H -> H)
         (e z : nat -> H) (k : nat) (P : R),
  linop K -> adjoint K Ks -> strongly_convex_on C r 0 ->
  model_minimizer C r Ks xm ->
  has_gradient (psi_dual r Ks xm) gpsi ->
  linear B -> symmetric B ->
  convex (fun u => / 2 * ip u (B u) - psi_dual r Ks xm u) ->
  memory_from C r K Ks b xm xh y Sp ->
  1 <= P -> orthonormal e k ->
  (forall u, (forall i, (i < k)%nat -> ip (e i) u = 0) -> ip u (add u (B u)) <= P * ip u u) ->
  (forall i, (i < k)%nat -> Sp 0%nat (z i)) ->
  forall N,
  let g := gap r K Ks b xm xh y in
  let Dd := D r Ks b xm in
  let En := exp (- (INR N - 2 * rsum (fun i => ip (sub (e i) (z i)) (sub (e i) (z i))) k - / 2) / Theta P) in
  g N <= g 0%nat * En /\
  (forall ystar, (forall u, Dd u <= Dd ystar) ->
     (forall z0, Sp 0%nat z0 ->
       Dd ystar - Dd (y N) <= (Dd ystar - Dd (y 0%nat) + / 2 * ip (sub ystar z0) (sub ystar z0)) * En) /\
     Dd ystar - Dd (y N) <= 2 * (Dd ystar - Dd (y 0%nat)) * En).
Proof.
  intros X H C r K Ks b xm xh y Sp gpsi B e z k P Kl Ka Sc0 Hx Dp Bl Bs HA Al HP He Ho Hz N.
  apply (warm_rate C r K Ks b xm Kl Ka Hx Sc0 B Bl (upper_of_A C r K Ks b xm Ka Hx gpsi B Dp Bl Bs HA)
    xh y Sp Al e k P HP He); [|exact Hz].
  intros u Hu. assert (Q := Ho u Hu). rewrite ip_add_r in Q. lra.
Qed.

(* Corollary seq. Problem i has the data C i, r i, b i, mu i; K is common.
   It takes It i iterations: the test F(xh_{t+1}) - D(y_t) <= eps failed in
   iteration It i - 1. The space of its last iteration, with the residual of
   the next problem added, is the start space of problem i+1.
   sig2 is sigma_{k+1}^2. *)
Theorem sequences :
  forall (X H : IPS) (K : X -> H) (Ks : H -> X) (C : nat -> X -> Prop) (r : nat -> X -> R) (b : nat -> H)
         (xm : nat -> H -> X) (mu eps : nat -> R) (xh : nat -> nat -> X) (y : nat -> nat -> H)
         (Sp : nat -> nat -> H -> Prop) (It : nat -> nat) (e : nat -> H) (k : nat) (sig2 : R),
  linop K -> adjoint K Ks ->
  (forall i, 0 < mu i /\ 0 < eps i /\ strongly_convex_on (C i) (r i) (mu i) /\ model_minimizer (C i) (r i) Ks (xm i)) ->
  (forall i, memory_from (C i) (r i) K Ks (b i) (xm i) (xh i) (y i) (Sp i)) ->
  (forall i u, Sp (S i) 0%nat u <-> Splus (Sp i (It i - 1)%nat) (sub (K (xh (S i) 0%nat)) (b (S i))) u) ->
  (forall i t, It i = S (S t) -> eps i < F (r i) K (b i) (xh i (S t)) - D (r i) Ks (b i) (xm i) (y i t)) ->
  0 <= sig2 -> orthonormal e k ->
  (forall u, (forall i, (i < k)%nat -> ip (e i) u = 0) -> ip u (K (Ks u)) <= sig2 * ip u u) ->
  forall M : nat,
  rsum (fun i => Rmax 0 (INR (It i) - 5 / 2)) M <=
    2 * INR k + rsum (fun i => Theta (1 + sig2 / mu i) *
                       Rmax 0 (ln (gap (r i) K Ks (b i) (xm i) (xh i) (y i) 0 / eps i))) M.
Proof.
  intros X H K Ks C r b xm mu eps xh y Sp It e k sig2 Kl Ka Dat Al Pass Stop S2 He Ho M.
  set (cost := fun i => Theta (1 + sig2 / mu i) * Rmax 0 (ln (gap (r i) K Ks (b i) (xm i) (xh i) (y i) 0 / eps i))).
  assert (Fin := fun i t => fr_fin (C i) (r i) K Ks (b i) (xm i) (xh i) (y i) (Sp i) (Al i) t).
  assert (One : forall i u0 n0 u m, fin_dim (Sp i 0%nat) u0 n0 -> fin_dim (Sp i (It i - 1)%nat) u m ->
     Rmax 0 (INR (It i) - 5 / 2) <= 2 * (tr e k u m - tr e k u0 n0) + cost i).
  { intros i u0 n0 u m E0 E. destruct (Dat i) as [Hmu [Heps [Sc Hx]]].
    assert (Imu : 0 < / mu i) by (apply Rinv_0_lt_compat; exact Hmu).
    assert (HP : 1 <= 1 + sig2 / mu i) by (unfold Rdiv; assert (0 <= sig2 * / mu i) by (apply Rmult_le_pos; lra); lra).
    unfold cost.
    apply (problem_cost (C i) (r i) K Ks (b i) (xm i) Kl Ka Hx (sc_weaken X (C i) (r i) (mu i) (Rlt_le _ _ Hmu) Sc)
      (fun u => smul (/ mu i) (K (Ks u))) ltac:(apply B_linear; assumption) (fD_upper (C i) (r i) K Ks (b i) (xm i) Ka Hx (mu i) Hmu Sc)
      (xh i) (y i) (Sp i) (Al i) e k (1 + sig2 / mu i) HP He); [|exact Heps|apply Stop|exact E0|exact E].
    intros w Hw. rewrite ip_smul_r.
    replace ((1 + sig2 / mu i - 1) * ip w w) with (/ mu i * (sig2 * ip w w)) by (field; lra).
    apply Rmult_le_compat_l; [lra|apply Ho, Hw]. }
  assert (Sum : forall M u m, fin_dim (Sp M 0%nat) u m ->
     rsum (fun i => Rmax 0 (INR (It i) - 5 / 2)) M <= 2 * tr e k u m + rsum cost M).
  { clear M. induction M; intros u m E.
    - simpl. assert (T := tr_pos e k u m). lra.
    - destruct (Fin M 0%nat) as [u0 [n0 E0]]. destruct (Fin M (It M - 1)%nat) as [u1 [m1 E1]].
      assert (I := IHM u0 n0 E0). assert (O := One M u0 n0 u1 m1 E0 E1).
      assert (T : tr e k u1 m1 <= tr e k u m).
      { apply tr_mono. intros x Hx. apply E, Pass. exists x, 0. split; [apply E1, Hx|]. apply vext. ips. ring. }
      simpl. fold (cost M). lra. }
  destruct (Fin M 0%nat) as [u [m E]]. assert (T := tr_le e k u m He). assert (Q := Sum M u m E). fold cost. lra.
Qed.

(* Theta in the form used in the paper *)
Lemma Theta_seq : forall s mu, 0 < mu -> Theta (1 + s / mu) = / 4 * (1 + sqrt (9 + 8 * s / mu)).
Proof. intros s mu Hmu. unfold Theta. replace (1 + 8 * (1 + s / mu)) with (9 + 8 * s / mu) by (field; lra). field. Qed.

Print Assumptions warm_strongly_convex.
Print Assumptions warm_A.
Print Assumptions sequences.
