(* ==================================================================
   Proposition additive: additive term (8/5)(1 + Theta/(2P)) k + 3/4.

   Main results
     additive_A, additive_strongly_convex   certified gap and dual gap
     additive_gen                           general smooth functions
     additive_factor                        the factor of k is <= 2, P >= 3
   Scalar inequalities of the proof: loss_i is (i), elem is (elem),
   loss_ii is (ii), elem3 and elem4 are (iii), p_pos the polynomial p.
   The chain argument is tail, first, chain_rate, additive_scalar.
   Additional hypotheses compared with the paper: none. The constant
   obtained is 1/3 + 2/5 = 11/15; 3/4 is stated as in the paper.
   ================================================================== *)
Require Import Reals Lra Lia Psatz List.
Require Import Outliers Gap.
Import ListNotations.
Open Scope R_scope.

(* ------------------------------------------------------------------ *)
(* Scalar inequalities                                                 *)
(* ------------------------------------------------------------------ *)

Definition Kf (P : R) : R := 1 + Theta P / (2 * P).

Lemma Kf_ge_1 : forall P, 1 <= P -> 1 <= Kf P.
Proof.
  intros P HP. destruct (Theta_eq P HP) as [_ T1]. unfold Kf.
  assert (0 <= Theta P / (2 * P)); [|lra].
  apply Rmult_le_pos; [lra|]. apply Rlt_le, Rinv_0_lt_compat; lra.
Qed.

(* the factor of k is at most 2 for P >= 3 *)
Lemma Kf_le : forall P, 3 <= P -> 8 / 5 * Kf P <= 2.
Proof.
  intros P HP. destruct (Theta_eq P ltac:(lra)) as [E T1]. unfold Kf.
  assert (T : Theta P <= P / 2).
  { destruct (Rle_dec (Theta P) (P/2)); [assumption|exfalso]. nra. }
  assert (Theta P / (2 * P) <= / 4); [|lra].
  apply Rmult_le_reg_r with (2 * P); [lra|].
  replace (Theta P / (2*P) * (2*P)) with (Theta P) by (field; lra). lra.
Qed.

(* larger root of P x^2 + c x = h; c may be negative *)
Lemma root_spec2 : forall P c h, 1 <= P -> 0 <= h ->
  0 <= root P c h /\ P * (root P c h * root P c h) + c * root P c h = h
  /\ 0 <= 2 * P * root P c h + c.
Proof.
  intros P c h HP Hh. unfold root.
  assert (N : 0 <= c*c + 4*P*h) by nra.
  assert (Q := sqrt_sqrt _ N). set (q := sqrt (c*c+4*P*h)) in *.
  assert (Q0 : 0 <= q) by apply sqrt_pos. split; [|split].
  - apply Rmult_le_pos; [|apply Rlt_le, Rinv_0_lt_compat; lra]. nra.
  - replace (P * ((q - c)/(2*P) * ((q - c)/(2*P))) + c * ((q-c)/(2*P))) with ((q*q - c*c)/(4*P)) by (field; lra).
    rewrite Q. field. lra.
  - replace (2 * P * ((q-c)/(2*P)) + c) with q by (field; lra). exact Q0.
Qed.

Lemma root_lower : forall P c h w, 1 <= P -> 0 <= h -> P * (w * w) + c * w <= h -> w <= root P c h.
Proof.
  intros P c h w HP Hh E. destruct (root_spec2 P c h HP Hh) as [A [B D]].
  set (x := root P c h) in *. destruct (Rle_dec w x) as [|N]; [assumption|exfalso].
  assert (0 < P * ((w - x) * (w - x))) by (apply Rmult_lt_0_compat; nra).
  assert (0 <= (w - x) * (2*P*x + c)) by (apply Rmult_le_pos; lra).
  nra.
Qed.

Lemma root_le_1 : forall P c cp, 1 <= P -> cp <= 1 -> 0 <= c + cp -> root P c (c + cp) <= 1.
Proof.
  intros P c cp HP Hc Hh. destruct (root_spec2 P c (c+cp) HP Hh) as [A [B D]].
  set (x := root P c (c+cp)) in *. destruct (Rle_dec x 1) as [|N]; [assumption|exfalso].
  assert (0 < P * ((x - 1) * (x - 1))) by (apply Rmult_lt_0_compat; nra).
  nra.
Qed.

(* (i): the loss at an index with incoming coefficient c <= 1 *)
Lemma loss_i : forall P c z, 1 <= P -> c <= 1 -> 0 <= z <= 1 ->
  1 - Theta P * root P c (2 * z) <= Kf P * (1 - sqrt z).
Proof.
  intros P c z HP Hc Hz. destruct (Theta_eq P HP) as [E T1]. set (T := Theta P) in *.
  assert (Q := sqrt_sqrt z ltac:(lra)). assert (Q0 := sqrt_pos z). set (q := sqrt z) in *.
  assert (Q1 : q <= 1) by nra.
  set (K := Kf P). assert (KE : P * K = P + T / 2) by (unfold K, Kf; fold T; field; lra).
  set (w := (1 - K * (1 - q)) / T).
  assert (WE : T * w = 1 - K * (1 - q)) by (unfold w; field; lra).
  destruct (root_spec2 P c (2*z) HP ltac:(lra)) as [A _].
  destruct (Rle_dec w 0) as [Lw|Lw].
  - assert (T * w <= 0) by nra. assert (0 <= T * root P c (2*z)) by (apply Rmult_le_pos; lra). lra.
  - assert (M : P * (w * w) + w <= 2 * z).
    { apply Rmult_le_reg_l with (2 * (T * T)); [nra|].
      replace (2 * (T*T) * (P*(w*w)+w)) with (2 * (P * ((T*w)*(T*w)) + T * (T*w))) by ring.
      rewrite WE. rewrite <- Q. rewrite E. set (d := 1 - q). replace q with (1 - d) by (unfold d; ring).
      apply Rmult_le_reg_l with P; [lra|].
      replace (P * (2 * (P * ((1 - K*d)*(1 - K*d)) + T * (1 - K*d))))
        with (2 * (P*P - 2*P*(P*K)*d + (P*K)*(P*K)*(d*d) + T * (P - (P*K)*d))) by ring.
      rewrite KE.
      replace (P * ((P+T)*(2*((1-d)*(1-d))))) with (2 * (P * (P+T) * (1 - 2*d + d*d))) by ring.
      replace (2*(P*P - 2*P*(P+T/2)*d + (P+T/2)*(P+T/2)*(d*d) + T*(P-(P+T/2)*d)))
        with (2 * (P * (P+T) * (1 - 2*d + d*d)) + (T*T) * (d*d/2 - d)) by field.
      assert (0 <= d <= 1) by (unfold d; lra).
      assert (T*T*(d*d/2-d) <= 0); [|lra]. assert (0 <= T*T) by nra. nra. }
    assert (w <= root P c (2*z)).
    { apply root_lower; [exact HP|lra|]. nra. }
    assert (T * w <= T * root P c (2*z)) by (apply Rmult_le_compat_l; lra). lra.
Qed.

Lemma sqrt_ge : forall x m, 0 <= x -> (0 < m -> m * m <= x) -> m <= sqrt x.
Proof.
  intros x m Hx E. assert (Q := sqrt_sqrt x Hx). assert (Q0 := sqrt_pos x).
  destruct (Rle_dec m (sqrt x)); [assumption|exfalso]. assert (0 < m) by lra. specialize (E H). nra.
Qed.

(* (elem) *)
Lemma elem : forall al rh, 0 <= al <= 5/8 -> 0 <= rh -> rh * rh <= al * (1 - al) / 2 ->
  1 - sqrt (1 - al - rh) <= 11/10 * al + / 2 * rh /\ 0 < 1 - al - rh.
Proof.
  intros al rh Ha Hr Hb.
  assert (A1 : 11/10 * rh <= 1075/1000 - 1085/1000 * al).
  { destruct (Rle_dec (11/10*rh) (1075/1000 - 1085/1000*al)); [assumption|exfalso].
    assert (0 < 1075/1000 - 1085/1000*al) by lra. nra. }
  assert (Pz : 0 < 1 - al - rh) by nra.
  split; [|exact Pz].
  assert (S := sqrt_ge (1 - al - rh) (1 - 11/10*al - /2*rh) ltac:(lra)).
  assert (1 - 11/10*al - /2*rh <= sqrt (1 - al - rh)); [apply S|lra].
  intros _. nra.
Qed.

(* (ii): the last index of a chain with at least two elements *)
Lemma loss_ii : forall al rh rh' be, 0 <= al <= 5/8 -> 0 <= rh -> 0 <= rh' -> 0 <= be <= 1 ->
  rh * rh + rh' * rh' <= al * (1 - al) -> rh' * rh' <= al * be ->
  rh' * rh' <= be * (1 - be) ->
  let w := rh' * rh' / (1 - be) in
  0 <= 1 - al - / 2 * (rh + w) ->
  1 - sqrt (1 - al - / 2 * (rh + w)) <= 11/10 * al + / 4 * rh + 8/5 * be.
Proof.
  intros al rh rh' be Ha Hr Hr' Hbe B1 B2 B3 w Hz.
  assert (S0 := sqrt_pos (1 - al - /2*(rh+w))).
  destruct (Rle_dec (5/8) be) as [L|L]; [lra|].
  assert (I : 0 < / (1 - be)) by (apply Rinv_0_lt_compat; lra).
  assert (W : w * (1 - be) = rh' * rh') by (unfold w; field; lra).
  assert (W0 : 0 <= w) by (unfold w; apply Rmult_le_pos; [nra|lra]).
  destruct (Rle_dec rh' (1 - be)) as [M|M].
  - assert (W1 : w <= rh').
    { apply Rmult_le_reg_r with (1 - be); [lra|]. rewrite W. nra. }
    destruct (elem al (/2*(rh+w)) Ha ltac:(lra)) as [E _].
    { assert (w * w <= rh' * rh') by nra. assert (Z := Rle_0_sqr (rh - w)). unfold Rsqr in Z. nra. }
    assert (W2 : w <= 5/3 * be).
    { apply Rmult_le_reg_r with (1 - be); [lra|]. rewrite W. nra. }
    lra.
  - assert (B : / 2 < be) by nra.
    assert (A : 9/40 < al).
    { assert ((1-be)*(1-be) < al * be) by nra. nra. }
    lra.
Qed.

(* the polynomial p of (iii) *)
Definition p (t : R) : R :=
  1/9 - 1/3 * t + 731/360 * (t*t) - 43/30 * (t*t*t) - 169/450 * (t*t*t*t).

Lemma p_pos : forall t, 0 <= t <= 99/100 -> 0 < p t.
Proof.
  intros t Ht. unfold p. destruct (Rle_dec t (/2)) as [L|L].
  - assert (A : t*t*t <= /2*(t*t)) by nra. assert (B : t*t*t*t <= /4*(t*t)) by nra. nra.
  - assert (A : 0 <= (t - /2) * (99/100 - t)) by nra.
    (* p minus its chord on [1/2, 99/100] is (t-1/2)(99/100-t) q(t), q > 0 *)
    assert (B : 0 <= (t - /2) * (99/100 - t) * t) by nra.
    assert (D : 0 <= (t - /2) * (99/100 - t) * (t * t)) by nra.
    nra.
Qed.

(* first index of a chain, c^- = 0: 1 - Theta theta <= 1 - sqrt (c/2) *)
Lemma loss_first : forall P c, 1 <= P -> 0 <= c ->
  1 - Theta P * root P 0 (0 + c) <= 1 - sqrt (c / 2).
Proof.
  intros P c HP Hc. destruct (Theta_eq P HP) as [E T1]. set (T := Theta P) in *.
  destruct (root_spec2 P 0 (0+c) HP ltac:(lra)) as [A [B _]]. set (x := root P 0 (0+c)) in *.
  assert (sqrt (c/2) <= T * x); [|lra].
  rewrite <- (sqrt_square (T*x)) by (apply Rmult_le_pos; lra). apply sqrt_le_1.
  - lra.
  - apply Rle_0_sqr.
  - replace (T*x*(T*x)) with ((2*(T*T))*(x*x)/2) by field. rewrite E.
    assert (0 <= T * (x*x)) by (apply Rmult_le_pos; nra). lra.
Qed.

(* (iii), chain with at least two elements *)
Lemma elem3 : forall al rh, 0 <= al <= 5/8 -> 0 <= rh <= 1 - al -> rh * rh <= al * (1 - al) ->
  1 - sqrt ((1 - al - rh) / 2) <= 1/3 + 11/10 * al + / 4 * rh.
Proof.
  intros al rh Ha Hr Hb.
  assert (S := sqrt_ge ((1 - al - rh)/2) (2/3 - 11/10*al - /4*rh) ltac:(lra)).
  assert (2/3 - 11/10*al - /4*rh <= sqrt ((1-al-rh)/2)); [apply S|lra]. clear S. intro Om.
  set (A := 2/3 - 11/10*al).
  destruct (Rle_dec (4*A) (1 - al)) as [L|L].
  - (* the difference decreases in rh up to 4A *)
    unfold A in L. set (o := 2/3 - 11/10*al - /4*rh) in *.
    assert (o * o <= o) by (assert (o <= 1) by (unfold o; lra); nra).
    apply Rle_trans with (1 := H). unfold o. unfold o in Om. lra.
  - assert (al < 4903/10000) by (unfold A in L; lra).
    assert (Q0 : 0 <= al / (1 - al)) by (apply Rmult_le_pos; [lra|apply Rlt_le, Rinv_0_lt_compat; lra]).
    set (t := sqrt (al/(1-al))). assert (T0 : 0 <= t) by apply sqrt_pos.
    assert (T2 : t * t = al / (1-al)) by (apply sqrt_sqrt; exact Q0).
    assert (T3 : t*t*(1-al) = al) by (rewrite T2; field; lra).
    assert (T4 : t <= 99/100).
    { destruct (Rle_dec t (99/100)); [assumption|exfalso].
      assert (9801/10000 <= t * t) by nra.
      assert (9801/10000 * (1 - al) <= t * t * (1 - al)) by (apply Rmult_le_compat_r; lra). lra. }
    assert (Pp := p_pos t (conj T0 T4)).
    set (r1 := t * (1 - al)).
    assert (R1 : r1 * r1 = al * (1-al)) by (unfold r1; rewrite <- T3 at 3; ring).
    assert (R0 : 0 <= r1) by (unfold r1; apply Rmult_le_pos; lra).
    assert (R2 : rh <= r1) by nra.
    assert (F1 : (A - /4*r1)*(A - /4*r1) <= (1 - al - r1)/2).
    { assert (E1 : (1-al) * (1 + t*t) = 1) by lra.
      assert (E2 : (1 - al - r1)/2 - (A - /4*r1)*(A - /4*r1) = (1-al)*(1-al)/2 * p t).
      { unfold A, r1. 
        replace (2/3 - 11/10*al - /4*(t*(1-al))) with ((1-al)*(2/3 - /4*t - 13/30*(t*t))).
        - replace (1 - al - t*(1-al)) with ((1-al)*((1-al)*(1+t*t))*(1-t)) by (rewrite E1; ring).
          unfold p. field.
        - replace (2/3 - 11/10*al) with (2/3*((1-al)*(1+t*t)) - 11/10*(t*t*(1-al))) by (rewrite E1, T3; ring).
          field. }
      assert (0 <= (1-al)*(1-al)/2 * p t) by (apply Rmult_le_pos; nra). lra. }
    assert (Hd : 0 <= (r1 - rh) * (/2 - /4*((A - /4*rh) + (A - /4*r1)))).
    { apply Rmult_le_pos; [lra|]. unfold A. lra. }
    unfold A in *. lra.
Qed.

(* (iii), chain with one element *)
Lemma elem4 : forall al rh' be, 0 <= al <= 5/8 -> 0 <= be <= 1 -> 
  rh' * rh' <= al * be -> let w := rh' * rh' / (1 - be) in 0 <= 1 - al - w ->
  1 - sqrt ((1 - al - w) / 2) <= 1/3 + 8/5 * (al + be).
Proof.
  intros al rh' be Ha Hb B2 w Hz. assert (S0 := sqrt_pos ((1 - al - w)/2)).
  destruct (Rle_dec (5/8) be) as [L|L]; [lra|].
  assert (I : 0 < / (1 - be)) by (apply Rinv_0_lt_compat; lra).
  assert (W : w * (1 - be) = rh' * rh') by (unfold w; field; lra).
  assert (W0 : 0 <= w) by (unfold w; apply Rmult_le_pos; [nra|lra]).
  assert (W2 : w <= 5/3 * be).
  { apply Rmult_le_reg_r with (1 - be); [lra|]. rewrite W. nra. }
  assert (S := sqrt_ge ((1-al-w)/2) (7/10*(1-al-w)) ltac:(lra)).
  assert (7/10*(1-al-w) <= sqrt ((1-al-w)/2)); [apply S; intros _; nra|lra].
Qed.

(* ------------------------------------------------------------------ *)
(* The chain argument, for scalar data                                 *)
(* ------------------------------------------------------------------ *)

Fixpoint lsum (al : nat -> R) (l : list nat) : R :=
  match l with nil => 0 | t :: l' => al t + lsum al l' end.

Section Chain.
Variables (P : R) (N : nat) (al G L : nat -> R) (rh : nat -> nat -> R).
(* W t x: x is an upper bound of an admissible potential gamma_t *)
Variable W : nat -> R -> Prop.
Hypothesis HP : 1 <= P.
Hypothesis Hal : forall t, 0 <= al t <= 1.
Hypothesis HG : forall t, 0 <= G t.
Hypothesis Hrh : forall s t, 0 <= rh s t.
Hypothesis rh_sym : forall s t, rh s t = rh t s.
(* (bessel) *)
Hypothesis B1 : forall s t t', s <> t -> s <> t' -> t <> t' ->
  rh s t * rh s t + rh s t' * rh s t' <= al s * (1 - al s).
Hypothesis B2 : forall s t, s <> t -> rh s t * rh s t <= al s * al t.
Hypothesis B3 : forall s t, s <> t -> rh s t * rh s t <= (1 - al s) * (1 - al t).
(* (pairgain) in the two forms that are used *)
Hypothesis gain1 : forall s t, (s < t)%nat ->
  (1 - al s - rh s t) * G s + (1 - al t - rh s t) * G t <= 2 * P * (L s - L t).
Hypothesis gain2 : forall s t, (s < t)%nat ->
  (1 - al s - rh s t * rh s t / (1 - al t)) * G s <= 2 * P * (L s - L t).
Hypothesis Lmono : forall s t, (s < t)%nat -> L t <= L s.
Hypothesis W_step : forall t x th, 0 <= th <= 1 -> W t x ->
  W (S t) ((1 - th) * x + / 2 * (th * th) * G t - (L t - L (S t))).
Hypothesis W_up : forall t x x', W t x -> x <= x' -> W t x'.
Hypothesis W_pos : forall t x, W t x -> 0 <= x.

Let T := Theta P.
Let K := Kf P.

Lemma B1' : forall s t, s <> t -> rh s t * rh s t <= al s * (1 - al s).
Proof.
  intros s t D. assert (Q := B1 s t (S (s + t)) D ltac:(lia) ltac:(lia)).
  assert (Z := Rle_0_sqr (rh s (S (s+t)))). unfold Rsqr in Z. lra.
Qed.

(* theta in iteration s, theta = 0 in the iterations between s and m *)
Lemma jump : forall s x th, 0 <= th <= 1 -> W s x -> forall m, (s < m)%nat ->
  W m ((1 - th) * x + / 2 * (th * th) * G s - (L s - L m)).
Proof.
  intros s x th Hth Hw m Hm. induction Hm.
  - apply W_step; assumption.
  - apply (W_up _ _ _ (W_step _ _ 0 ltac:(lra) IHHm)). lra.
Qed.

Lemma link : forall s m x X cm cp cm', (s < m)%nat -> W s x ->
  x + cm / (2 * P) * G s <= X -> 0 <= X -> cp <= 1 -> 0 <= cm + cp ->
  cp * G s + cm' * G m <= 2 * P * (L s - L m) ->
  exists x', W m x' /\ x' + cm' / (2 * P) * G m <= X * exp (- root P cm (cm + cp)).
Proof.
  intros s m x X cm cp cm' Hm Hw HX X0 Hcp Hh Gn.
  destruct (root_spec2 P cm (cm+cp) HP Hh) as [A [B _]].
  assert (A1 := root_le_1 P cm cp HP Hcp Hh). set (th := root P cm (cm+cp)) in *.
  exists ((1 - th) * x + / 2 * (th * th) * G s - (L s - L m)).
  split; [apply jump; auto|].
  assert (E1 : cp / (2*P) * G s + cm' / (2*P) * G m <= L s - L m).
  { apply Rmult_le_reg_l with (2*P); [lra|].
    replace (2*P*(cp/(2*P)*G s + cm'/(2*P)*G m)) with (cp * G s + cm' * G m) by (field; lra). exact Gn. }
  assert (E2 : / 2 * (th*th) * G s = (cm + cp - cm * th) / (2*P) * G s).
  { rewrite <- B. field. lra. }
  apply Rle_trans with ((1 - th) * X).
  - apply Rle_trans with ((1 - th) * (x + cm/(2*P)*G s)).
    + replace ((1-th)*(x + cm/(2*P)*G s)) with
        ((1-th)*x + (cm + cp - cm*th)/(2*P)*G s - cp/(2*P)*G s) by (field; lra). lra.
    + apply Rmult_le_compat_l; lra.
  - rewrite Rmult_comm. apply Rmult_le_compat_l; [exact X0|].
    assert (Z := exp_ineq1_le (- th)). lra.
Qed.

Definition lastc (s : nat) : R := 1 - al s - rh s N * rh s N / (1 - al N).

Lemma lastc_frac : forall s, s <> N -> 0 <= rh s N * rh s N / (1 - al N) /\
  rh s N * rh s N <= al N * (1 - al N).
Proof.
  intros s D. split.
  - assert (Z := Rle_0_sqr (rh s N)). unfold Rsqr in Z. assert (Q := Hal N).
    destruct (Req_dec (1 - al N) 0) as [E|E].
    + rewrite E. unfold Rdiv. rewrite Rinv_0. lra.
    + apply Rmult_le_pos; [exact Z|]. apply Rlt_le, Rinv_0_lt_compat. lra.
  - rewrite rh_sym. apply B1'. lia.
Qed.

Lemma exp_split : forall X a b, X * exp (- a) * exp (- b) = X * exp (- (a + b)).
Proof. intros. rewrite Rmult_assoc, <- exp_plus. f_equal. f_equal. ring. Qed.

(* the last index s of the chain, not the first one *)
Lemma tail_last : forall s r0 X x, (s < N)%nat -> al s <= 5/8 -> 0 <= r0 ->
  r0 * r0 + rh s N * rh s N <= al s * (1 - al s) ->
  0 <= (1 - al s - r0) + lastc s ->
  W s x -> x + (1 - al s - r0) / (2*P) * G s <= X -> 0 <= X ->
  exists Sg, W N (X * exp (- Sg)) /\
    1 - K * (11/10 * al s + / 4 * r0 + 8/5 * al N) <= T * Sg.
Proof.
  intros s r0 X x Hs A5 R0 Be Hh Hw HX X0.
  destruct (lastc_frac s ltac:(lia)) as [Fr FrB]. assert (As := Hal s). assert (AN := Hal N).
  destruct (link s N x X (1 - al s - r0) (lastc s) 0 Hs Hw HX X0) as [x' [W' E']].
  - unfold lastc. lra.
  - exact Hh.
  - rewrite Rmult_0_l, Rplus_0_r. apply gain2. exact Hs.
  - exists (root P (1 - al s - r0) ((1 - al s - r0) + lastc s)). split.
    + apply W_up with (1 := W'). lra.
    + set (z := 1 - al s - / 2 * (r0 + rh s N * rh s N / (1 - al N))).
      assert (Z : (1 - al s - r0) + lastc s = 2 * z) by (unfold z, lastc; lra).
      rewrite Z in *.
      assert (I := loss_i P (1 - al s - r0) z HP ltac:(lra) ltac:(split; [lra|unfold z; lra])).
      assert (II := loss_ii (al s) r0 (rh s N) (al N) (conj (proj1 As) A5) R0 (Hrh s N) AN Be
         (B2 s N ltac:(lia)) FrB ltac:(fold z; lra)). fold z in II.
      fold T K in I. assert (K1 := Kf_ge_1 P HP). fold K in K1.
      assert (K * (1 - sqrt z) <= K * (11/10 * al s + /4*r0 + 8/5*al N)) by (apply Rmult_le_compat_l; lra).
      lra.
Qed.

Fixpoint ok (s : nat) (l : list nat) : Prop :=
  al s <= 5/8 /\ match l with nil => (s < N)%nat | m :: l' => (s < m)%nat /\ ok m l' end.

Lemma ok_lt : forall l s, ok s l -> (s < N)%nat.
Proof. induction l; intros s [H1 H2]; [exact H2|]. destruct H2 as [H2 H3]. apply IHl in H3. lia. Qed.

Lemma lsum_pos : forall l, 0 <= lsum al l.
Proof. induction l; simpl; [lra|]. assert (Q := Hal a). lra. Qed.

(* two neighbouring coefficients cannot both be negative *)
Lemma neg_neg : forall a r r', r * r + r' * r' <= a * (1 - a) -> 3/8 <= r -> 0 <= 1 - a -> r' <= 1 - a.
Proof. intros a r r' E A B. destruct (Rle_dec r' (1 - a)); [assumption|exfalso].
  assert (9/64 <= r * r) by nra. assert ((1 - a) * (1 - a) <= r' * r') by nra.
  assert (Z := Rle_0_sqr ((1 - a) - /4)). unfold Rsqr in Z. lra.
Qed.

Lemma lastc_pos : forall s, s <> N -> 0 <= lastc s.
Proof.
  intros s D. unfold lastc. assert (As := Hal s). assert (AN := Hal N).
  destruct (Req_dec (1 - al N) 0) as [E|E].
  - rewrite E. unfold Rdiv. rewrite Rinv_0. lra.
  - assert (rh s N * rh s N / (1 - al N) <= 1 - al s); [|lra].
    apply Rmult_le_reg_r with (1 - al N); [lra|].
    replace (rh s N * rh s N / (1 - al N) * (1 - al N)) with (rh s N * rh s N) by (field; exact E).
    apply B3. exact D.
Qed.

Lemma rh_mean : forall s m, s <> m -> rh s m <= / 2 * (al s + al m).
Proof.
  intros s m D. assert (Q := B2 s m D). assert (Q0 := Hrh s m).
  assert (As := Hal s). assert (Am := Hal m).
  assert (Z := Rle_0_sqr (al s - al m)). unfold Rsqr in Z.
  destruct (Rle_dec (rh s m) (/2*(al s + al m))); [assumption|exfalso]. nra.
Qed.

(* a removed index has al > 1/2, so its loss 1 is less than 8/5 al + 1/5 *)
Lemma removed_half : forall s m, s <> m -> al m <= 5/8 -> 1 - al m < rh s m -> / 2 < al m.
Proof.
  intros s m D A R0. assert (Q := B1' m s ltac:(lia)). rewrite rh_sym in Q. nra.
Qed.

(* a chain s :: l whose first element has an incoming coefficient *)
Lemma tail : forall l s r0 X x, ok s l -> 0 <= r0 ->
  (forall u, (s < u)%nat -> r0 * r0 + rh s u * rh s u <= al s * (1 - al s)) ->
  (l = nil -> 0 <= (1 - al s - r0) + lastc s) ->
  W s x -> x + (1 - al s - r0) / (2*P) * G s <= X -> 0 <= X ->
  exists Sg, W N (X * exp (- Sg)) /\
    1 + INR (length l) - K * (/ 4 * r0 + 27/20 * al s + 8/5 * (lsum al l + al N)) - 1/5 <= T * Sg.
Proof.
  assert (K1 := Kf_ge_1 P HP). fold K in K1.
  induction l as [|m l IH]; intros s r0 X x Ok R0 Be Hl Hw HX X0.
  - destruct Ok as [A5 Hs].
    destruct (tail_last s r0 X x Hs A5 R0 (Be N Hs) (Hl eq_refl) Hw HX X0) as [Sg [W1 E1]].
    exists Sg. split; [exact W1|]. simpl. assert (0 <= K * al s) by (apply Rmult_le_pos; [lra|apply Hal]). lra.
  - assert (OkN := ok_lt _ _ Ok). destruct Ok as [A5 [Hsm Okm]].
    assert (OkmN := ok_lt _ _ Okm). assert (As := Hal s). assert (Am := Hal m).
    set (r := rh s m) in *. assert (Rr : 0 <= r) by apply Hrh.
    assert (Bs := Be m Hsm). fold r in Bs.
    assert (Rsq := rh_mean s m ltac:(lia)). fold r in Rsq.
    (* is m the last index, with a negative coefficient sum? *)
    assert (Dec : (l = nil /\ (1 - al m - r) + lastc m < 0) \/
                  (l = nil -> 0 <= (1 - al m - r) + lastc m)).
    { destruct l; [|right; discriminate].
      destruct (Rlt_dec ((1 - al m - r) + lastc m) 0); [left; auto|right; intros; lra]. }
    destruct Dec as [[-> Neg]|Pos].
    + (* m is removed, s becomes the last index *)
      destruct Okm as [Am5 _].
      assert (Cm := lastc_pos m ltac:(lia)). assert (Cs := lastc_pos s ltac:(lia)).
      assert (R1 := neg_neg (al s) r r0 ltac:(lra) ltac:(lra) ltac:(lra)).
      assert (Hm := removed_half s m ltac:(lia) Am5 ltac:(fold r; lra)).
      destruct (tail_last s r0 X x OkN A5 R0 (Be N OkN) ltac:(lra) Hw HX X0) as [Sg [W1 E1]].
      exists Sg. split; [exact W1|]. simpl.
      assert (0 <= K * al s) by (apply Rmult_le_pos; lra).
      assert (al m <= K * al m) by nra. lra.
    + (* ordinary step from s to m *)
      set (z := 1 - al s - / 2 * (r0 + r)).
      assert (Z : (1 - al s - r0) + (1 - al s - r) = 2 * z) by (unfold z; lra).
      destruct (elem (al s) (/2*(r0+r)) (conj (proj1 As) A5) ltac:(lra)) as [El Ez].
      { assert (Y := Rle_0_sqr (r0 - r)). unfold Rsqr in Y. lra. }
      fold z in El, Ez.
      destruct (link s m x X (1 - al s - r0) (1 - al s - r) (1 - al m - r) Hsm Hw HX X0)
        as [x' [W' E']]; [lra|lra|apply (gain1 s m Hsm)|].
      rewrite Z in E'. set (th := root P (1 - al s - r0) (2*z)) in *.
      destruct (IH m r (X * exp (- th)) x' Okm Rr) as [Sg [W1 E1]]; auto.
      * intros u Hu. unfold r. rewrite rh_sym. apply B1; lia.
      * apply Rmult_le_pos; [exact X0|apply Rlt_le, exp_pos].
      * exists (th + Sg). rewrite <- exp_split. split; [exact W1|].
        assert (I := loss_i P (1 - al s - r0) z HP ltac:(lra) ltac:(split; [lra|unfold z; lra])).
        fold T K th in I.
        assert (K * (1 - sqrt z) <= K * (11/10 * al s + /4*r0 + /4*r)) by (apply Rmult_le_compat_l; lra).
        assert (K * r <= K * (/2 * (al s + al m))) by (apply Rmult_le_compat_l; lra).
        simpl length. rewrite S_INR. simpl lsum. lra.
Qed.

(* the chain consists of s only *)
Lemma first_one : forall s x, (s < N)%nat -> al s <= 5/8 -> W s x ->
  exists Sg, W N (x * exp (- Sg)) /\ 1 - 1/3 - 8/5 * (al s + al N) <= T * Sg.
Proof.
  intros s x Hs A5 Hw. assert (As := Hal s). assert (AN := Hal N).
  assert (Cs := lastc_pos s ltac:(lia)). destruct (lastc_frac s ltac:(lia)) as [Fr _].
  destruct (link s N x x 0 (lastc s) 0 Hs Hw) as [x' [W' E']].
  - unfold Rdiv. rewrite !Rmult_0_l. lra.
  - apply (W_pos _ _ Hw).
  - unfold lastc. lra.
  - lra.
  - rewrite Rmult_0_l, Rplus_0_r. apply gain2. exact Hs.
  - exists (root P 0 (0 + lastc s)). split; [apply W_up with (1 := W'); lra|].
    assert (I := loss_first P (lastc s) HP Cs). fold T in I.
    assert (E := elem4 (al s) (rh s N) (al N) (conj (proj1 As) A5) AN (B2 s N ltac:(lia)) Cs).
    unfold lastc in *. lra.
Qed.

(* the first index s has a nonnegative outgoing coefficient *)
Lemma first : forall l s x, ok s l ->
  (match l with nil => True | m :: _ => rh s m <= 1 - al s end) -> W s x ->
  exists Sg, W N (x * exp (- Sg)) /\
    1 + INR (length l) - K * (8/5 * (al s + lsum al l + al N)) - 1/3 - 1/5 <= T * Sg.
Proof.
  assert (K1 := Kf_ge_1 P HP). fold K in K1. assert (AN := Hal N).
  intros l s x Ok Ho Hw. assert (OkN := ok_lt _ _ Ok). assert (As := Hal s).
  destruct l as [|m l]; destruct Ok as [A5 Ok].
  - destruct (first_one s x OkN A5 Hw) as [Sg [W1 E1]]. exists Sg. split; [exact W1|].
    simpl. assert (al s + al N <= K * (al s + al N)) by nra. lra.
  - destruct Ok as [Hsm Okm]. assert (OkmN := ok_lt _ _ Okm). assert (Am := Hal m).
    set (r := rh s m) in *. assert (Rr : 0 <= r) by apply Hrh.
    assert (Rsq := rh_mean s m ltac:(lia)). fold r in Rsq.
    assert (Dec : (l = nil /\ (1 - al m - r) + lastc m < 0) \/
                  (l = nil -> 0 <= (1 - al m - r) + lastc m)).
    { destruct l; [|right; discriminate].
      destruct (Rlt_dec ((1 - al m - r) + lastc m) 0); [left; auto|right; intros; lra]. }
    destruct Dec as [[-> Neg]|Pos].
    + destruct Okm as [Am5 _]. assert (Cm := lastc_pos m ltac:(lia)).
      assert (Hm := removed_half s m ltac:(lia) Am5 ltac:(fold r; lra)).
      destruct (first_one s x OkN A5 Hw) as [Sg [W1 E1]]. exists Sg. split; [exact W1|].
      simpl. assert (al s + al m + al N <= K * (al s + al m + al N)) by nra. lra.
    + destruct (link s m x x 0 (1 - al s - r) (1 - al m - r) Hsm Hw) as [x' [W' E']].
      * unfold Rdiv. rewrite !Rmult_0_l. lra.
      * apply (W_pos _ _ Hw).
      * lra.
      * lra.
      * apply (gain1 s m Hsm).
      * set (th := root P 0 (0 + (1 - al s - r))) in *.
        destruct (tail l m r (x * exp (- th)) x' Okm Rr) as [Sg [W1 E1]]; auto.
        -- intros u Hu. unfold r. rewrite rh_sym. apply B1; lia.
        -- apply Rmult_le_pos; [apply (W_pos _ _ Hw)|apply Rlt_le, exp_pos].
        -- exists (th + Sg). rewrite <- exp_split. split; [exact W1|].
           assert (I := loss_first P (1 - al s - r) HP ltac:(lra)). fold T th in I.
           assert (E := elem3 (al s) r (conj (proj1 As) A5) (conj Rr Ho) (B1' s m ltac:(lia))).
           assert (al s <= K * al s) by nra. assert (r <= K * r) by nra.
           assert (K * r <= K * (/2 * (al s + al m))) by (apply Rmult_le_compat_l; lra).
           simpl length. rewrite S_INR. simpl lsum. lra.
Qed.

Lemma chain_rate : forall l s x, ok s l -> W s x ->
  exists Sg, W N (x * exp (- Sg)) /\
    1 + INR (length l) - K * (8/5 * (al s + lsum al l + al N)) - 1/3 - 2/5 <= T * Sg.
Proof.
  assert (K1 := Kf_ge_1 P HP). fold K in K1.
  intros l s x Ok Hw. assert (As := Hal s).
  assert (Dec : (match l with nil => True | m :: _ => rh s m <= 1 - al s end) \/
     exists m l', l = m :: l' /\ 1 - al s < rh s m).
  { destruct l as [|m l]; [left; exact I|]. destruct (Rle_dec (rh s m) (1 - al s)); [left; assumption|].
    right. exists m, l. split; [reflexivity|lra]. }
  destruct Dec as [Ho|[m [l' [-> Neg]]]].
  - destruct (first l s x Ok Ho Hw) as [Sg [W1 E1]]. exists Sg. split; [exact W1|lra].
  - (* s is removed *)
    destruct Ok as [A5 [Hsm Okm]].
    assert (Hh : / 2 < al s) by (apply (removed_half m s ltac:(lia) A5); rewrite rh_sym; exact Neg).
    assert (Hwm : W m x).
    { apply (W_up _ _ _ (jump s x 0 ltac:(lra) Hw m Hsm)). assert (Q := Lmono s m Hsm). lra. }
    destruct (first l' m x Okm) as [Sg [W1 E1]]; [|exact Hwm|].
    + destruct l' as [|u l']; [exact I|]. destruct Okm as [_ [Hmu _]].
      apply (neg_neg (al m) (rh m s)).
      * apply B1; lia.
      * rewrite rh_sym. lra.
      * assert (Am := Hal m). lra.
    + exists Sg. split; [exact W1|]. simpl length. rewrite S_INR. simpl lsum.
      assert (al s <= K * al s) by nra. lra.
Qed.

(* the chain: all indices t < N with al t <= 5/8 *)
Definition good (t : nat) : bool := if Rle_dec (al t) (5/8) then true else false.

Lemma filter_ok : forall n b, (b + n = N)%nat ->
  match filter good (seq b n) with nil => True | s :: l => (b <= s)%nat /\ ok s l end.
Proof.
  induction n; intros b E; simpl; [exact I|]. specialize (IHn (S b) ltac:(lia)).
  unfold good at 1. destruct (Rle_dec (al b) (5/8)) as [A|A].
  - split; [lia|]. destruct (filter good (seq (S b) n)) as [|s l].
    + split; [exact A|lia].
    + destruct IHn as [H1 H2]. split; [exact A|]. split; [lia|exact H2].
  - destruct (filter good (seq (S b) n)) as [|s l]; [exact I|]. destruct IHn. split; [lia|assumption].
Qed.

Lemma filter_count : forall n b,
  INR n <= INR (length (filter good (seq b n))) + 8/5 * (lsum al (seq b n) - lsum al (filter good (seq b n))).
Proof.
  induction n; intros b; simpl seq; [simpl; lra|]. specialize (IHn (S b)). simpl filter.
  rewrite S_INR. simpl lsum. assert (Gb : good b = false -> 5/8 < al b).
  { unfold good. destruct (Rle_dec (al b) (5/8)); [discriminate|lra]. }
  destruct (good b).
  - simpl length. rewrite S_INR. simpl lsum. lra.
  - specialize (Gb eq_refl). lra.
Qed.

Lemma lsum_seq : forall n b, lsum al (seq b n) = rsum (fun i => al (b + i)%nat) n.
Proof.
  intros n; induction n; intro b; [reflexivity|]. rewrite seq_S.
  assert (Q : forall l t, lsum al (l ++ [t]) = lsum al l + al t).
  { induction l; intro t; simpl; [ring|]. rewrite IHl. ring. }
  rewrite Q, IHn. reflexivity.
Qed.

Theorem additive_scalar : forall k x, rsum al (S N) <= k -> W 0%nat x ->
  exists Sg, W N (x * exp (- Sg)) /\ INR N - 8/5 * K * k - 3/4 <= T * Sg.
Proof.
  assert (K1 := Kf_ge_1 P HP). fold K in K1. assert (AN := Hal N).
  intros k x Hk Hw. set (c := filter good (seq 0 N)).
  assert (Cn := filter_count N 0). fold c in Cn. rewrite lsum_seq in Cn. simpl plus in Cn.
  change (fun i => al i) with al in Cn. simpl rsum in Hk.
  assert (Ok := filter_ok N 0 eq_refl). fold c in Ok.
  assert (Lc := lsum_pos c).
  assert (Hw' : forall s, (0 <= s)%nat -> W s x).
  { intros s _. destruct s; [exact Hw|].
    apply (W_up _ _ _ (jump 0 x 0 ltac:(lra) Hw (S s) ltac:(lia))).
    assert (Q := Lmono 0%nat (S s) ltac:(lia)). lra. }
  assert (Kk : K * (rsum al N + al N) <= K * k) by (apply Rmult_le_compat_l; lra).
  assert (Df : 0 <= rsum al N - lsum al c).
  { assert (Q : forall n b, lsum al (filter good (seq b n)) <= lsum al (seq b n)).
    { induction n; intro b; simpl; [lra|]. specialize (IHn (S b)). assert (Ab := Hal b).
      destruct (good b); simpl; lra. }
    specialize (Q N 0%nat). fold c in Q. rewrite lsum_seq in Q. simpl plus in Q.
    change (fun i => al i) with al in Q. lra. }
  assert (Kd : rsum al N - lsum al c <= K * (rsum al N - lsum al c)) by nra.
  destruct c as [|s l].
  - (* no index in the chain *)
    exists 0. rewrite Ropp_0, exp_0, Rmult_1_r. split; [apply Hw'; lia|]. simpl in *.
    assert (0 <= K * al N) by (apply Rmult_le_pos; lra). lra.
  - destruct Ok as [_ Ok]. destruct (chain_rate l s x Ok (Hw' s ltac:(lia))) as [Sg [W1 E1]].
    exists Sg. split; [exact W1|]. simpl length in Cn. rewrite S_INR in Cn. simpl lsum in *. lra.
Qed.
End Chain.

(* ------------------------------------------------------------------ *)
(* The chain argument for the process                                  *)
(* ------------------------------------------------------------------ *)

Lemma cauchy_schwarz : forall (H : IPS) (u w : H), ip u w * ip u w <= ip u u * ip w w.
Proof.
  intros H u w. destruct (Req_dec (ip w w) 0) as [E|E].
  - rewrite (ip_def _ _ E). ips. lra.
  - assert (Q := ip_pos _ (sub u (smul (ip u w / ip w w) w))). revert Q. ips.
    rewrite (ip_sym _ w u). intro Q. assert (Pw := ip_pos _ w).
    apply Rmult_le_compat_l with (r := ip w w) in Q; [|exact Pw].
    match type of Q with _ <= ?z => replace z with (ip u u * ip w w - ip u w * ip u w) in Q by (field; exact E) end.
    lra.
Qed.

(* bound with the smaller additive term *)
Definition En_add (P : R) (k N : nat) : R :=
  exp (- (INR N - 8/5 * (1 + Theta P / (2 * P)) * INR k - 3/4) / Theta P).

Section ProcessAdd.
Context {H : IPS}.
Variables (f : H -> R) (grad B : H -> H).
Hypothesis Blin : linear B.
Hypothesis low : lower_bound f grad.
Hypothesis upp : upper_bound f grad B.
Variables (e : nat -> H) (k : nat) (P : R).
Hypothesis HP : 1 <= P.
Hypothesis He : orthonormal e k.
Hypothesis Hout : forall u, (forall i, (i < k)%nat -> ip (e i) u = 0) ->
  ip u (B u) <= (P - 1) * ip u u.
Variable y : nat -> H.
Hypothesis Ogg : forall t j, (j < t)%nat -> ip (grad (y t)) (grad (y j)) = 0.
Hypothesis Oy : forall t j, (j <= t)%nat -> ip (grad (y t)) (y j) = 0.

Let V := v grad y.
Let al := a grad e k y.
Let GG := G grad y.
(* u_t = E v_t and rho_{st} = max{0, -<u_s,u_t>} *)
Definition Ev (t : nat) : H := lincomb (fun i => ip (e i) (V t)) e k.
Definition rho (s t : nat) : R := Rmax 0 (- ip (Ev s) (Ev t)).

Lemma Ev_ip : forall s w, ip (Ev s) w = rsum (fun i => ip (e i) (V s) * ip (e i) w) k.
Proof. intros. unfold Ev. apply ip_lincomb. Qed.
Lemma Ev_Ev : forall s t, ip (Ev s) (Ev t) = ip (Ev s) (V t).
Proof.
  intros. rewrite !Ev_ip. apply rsum_ext. intros i Hi. unfold Ev at 1.
  rewrite (ip_e_lincomb e k _ i He Hi). reflexivity.
Qed.
Lemma Ev_al : forall s, ip (Ev s) (V s) = al s.
Proof. intro. apply Ev_ip. Qed.

Lemma V_norm : forall s, ip (V s) (V s) <= 1.
Proof. intro. apply v_norm. Qed.
Lemma V_orth : forall s t, s <> t -> ip (V s) (V t) = 0.
Proof. intros. apply (v_orth grad y Ogg); assumption. Qed.

Lemma rho_pos : forall s t, 0 <= rho s t.
Proof. intros; apply Rmax_l. Qed.
Lemma rho_sq : forall s t, rho s t * rho s t <= ip (Ev s) (Ev t) * ip (Ev s) (Ev t).
Proof.
  intros s t. unfold rho. set (c := ip (Ev s) (Ev t)).
  destruct (Rle_dec 0 (- c)); [rewrite Rmax_right by lra|rewrite Rmax_left by lra]; [lra|].
  assert (Z := Rle_0_sqr c). unfold Rsqr in Z. lra.
Qed.
Lemma rho_sym : forall s t, rho s t = rho t s.
Proof. intros. unfold rho. rewrite ip_sym. reflexivity. Qed.

Lemma residual_ip : forall s t, s <> t \/ s = t ->
  ip (sub (V s) (Ev s)) (sub (V t) (Ev t)) = ip (V s) (V t) - ip (Ev s) (Ev t).
Proof.
  intros s t _. assert (E1 := Ev_Ev s t). assert (E2 := Ev_Ev t s).
  assert (S1 := ip_sym _ (V s) (Ev t)). assert (S2 := ip_sym _ (Ev s) (Ev t)). ips. lra.
Qed.

Lemma al_range : forall t, 0 <= al t <= 1.
Proof.
  intro t. split; [apply a_pos|].
  assert (Q := ip_pos _ (sub (V t) (Ev t))). rewrite (residual_ip t t ltac:(auto)), Ev_Ev, Ev_al in Q.
  assert (N := V_norm t). lra.
Qed.

Lemma rho_B1 : forall s t t', s <> t -> s <> t' -> t <> t' ->
  rho s t * rho s t + rho s t' * rho s t' <= al s * (1 - al s).
Proof.
  intros s t t' D1 D2 D3.
  set (fam := fun i => match i with O => V s | S O => V t | _ => V t' end).
  assert (Q := bessel fam 3 (Ev s)). simpl rsum in Q.
  rewrite Ev_Ev, Ev_al in Q. rewrite !(ip_sym _ _ (Ev s)), Ev_al, <- !Ev_Ev in Q.
  assert (Q1 := rho_sq s t). assert (Q2 := rho_sq s t').
  assert (F1 : forall i j, (i < 3)%nat -> (j < 3)%nat -> i <> j -> ip (fam i) (fam j) = 0).
  { intros i j Hi Hj D. unfold fam.
    destruct i as [|[|[|i]]]; destruct j as [|[|[|j]]]; try lia; apply V_orth; auto. }
  assert (F2 : forall i, (i < 3)%nat -> ip (fam i) (fam i) <= 1).
  { intros i _. unfold fam. destruct i as [|[|i]]; apply V_norm. }
  specialize (Q F1 F2). lra.
Qed.

Lemma rho_B2 : forall s t, s <> t -> rho s t * rho s t <= al s * al t.
Proof.
  intros s t _. apply Rle_trans with (1 := rho_sq s t).
  apply Rle_trans with (1 := cauchy_schwarz _ _ _). rewrite !Ev_Ev, !Ev_al. lra.
Qed.

Lemma rho_B3 : forall s t, s <> t -> rho s t * rho s t <= (1 - al s) * (1 - al t).
Proof.
  intros s t D. apply Rle_trans with (1 := rho_sq s t).
  assert (Q := cauchy_schwarz _ (sub (V s) (Ev s)) (sub (V t) (Ev t))).
  rewrite !residual_ip in Q by auto. rewrite (V_orth s t D), (Ev_Ev s s), (Ev_Ev t t), !Ev_al in Q.
  assert (N1 := V_norm s). assert (N2 := V_norm t).
  assert (A1 := al_range s). assert (A2 := al_range t).
  assert (Q3 : (ip (V s) (V s) - al s) * (ip (V t) (V t) - al t) <= (1 - al s) * (1 - al t)).
  { assert (Z1 := ip_pos _ (sub (V s) (Ev s))). rewrite (residual_ip s s ltac:(auto)), Ev_Ev, Ev_al in Z1.
    apply Rmult_le_compat; try lra.
    assert (Z2 := ip_pos _ (sub (V t) (Ev t))). rewrite (residual_ip t t ltac:(auto)), Ev_Ev, Ev_al in Z2. lra. }
  lra.
Qed.

(* (pairgain) *)
Lemma pairgain : forall s t, (s < t)%nat ->
  2 * P * (f (y s) - f (y t)) >= (1 - al s) * GG s + (1 - al t) * GG t
     - 2 * rho s t * (sqrt (GG s) * sqrt (GG t)).
Proof.
  intros s t L. assert (Q := pair_gain_y f grad B Blin low upp e k P HP He Hout y Ogg Oy s t L).
  fold GG in Q. set (ds := sqrt (GG s)) in *. set (dt := sqrt (GG t)) in *.
  assert (D1 : ds * ds = GG s) by (apply sqrt_sqrt, ip_pos).
  assert (D2 : dt * dt = GG t) by (apply sqrt_sqrt, ip_pos).
  assert (E : rsum (fun i => ip (e i) (sub (g grad y s) (g grad y t)) * ip (e i) (sub (g grad y s) (g grad y t))) k
     = GG s * al s + GG t * al t - 2 * (ds * dt) * ip (Ev s) (Ev t)).
  { rewrite Ev_Ev, Ev_ip. unfold al, a. fold V.
    rewrite (rsum_ext _ (fun i => (GG s * (ip (e i) (V s) * ip (e i) (V s)) + GG t * (ip (e i) (V t) * ip (e i) (V t)))
       + (- 2 * (ds * dt)) * (ip (e i) (V s) * ip (e i) (V t)))).
    - rewrite !rsum_add, !rsum_scal. ring.
    - intros i _. ips. rewrite !(g_v grad y). fold GG V ds dt. rewrite <- D1, <- D2. ring. }
  rewrite E in Q.
  assert (R1 : - ip (Ev s) (Ev t) <= rho s t) by apply Rmax_r.
  assert (D0 : 0 <= ds * dt) by (apply Rmult_le_pos; apply sqrt_pos).
  assert (ds * dt * (- ip (Ev s) (Ev t)) <= ds * dt * rho s t) by (apply Rmult_le_compat_l; lra).
  lra.
Qed.

Lemma pairgain1 : forall s t, (s < t)%nat ->
  (1 - al s - rho s t) * GG s + (1 - al t - rho s t) * GG t <= 2 * P * (f (y s) - f (y t)).
Proof.
  intros s t L. assert (Q := pairgain s t L).
  assert (D1 : sqrt (GG s) * sqrt (GG s) = GG s) by (apply sqrt_sqrt, ip_pos).
  assert (D2 : sqrt (GG t) * sqrt (GG t) = GG t) by (apply sqrt_sqrt, ip_pos).
  set (ds := sqrt (GG s)) in *. set (dt := sqrt (GG t)) in *.
  assert (Z := Rle_0_sqr (ds - dt)). unfold Rsqr in Z. assert (R0 := rho_pos s t).
  assert (rho s t * (2 * (ds * dt)) <= rho s t * (GG s + GG t)) by (apply Rmult_le_compat_l; lra).
  lra.
Qed.

Lemma pairgain2 : forall s t, (s < t)%nat ->
  (1 - al s - rho s t * rho s t / (1 - al t)) * GG s <= 2 * P * (f (y s) - f (y t)).
Proof.
  intros s t L. assert (Q := pairgain s t L).
  assert (D1 : sqrt (GG s) * sqrt (GG s) = GG s) by (apply sqrt_sqrt, ip_pos).
  assert (D2 : sqrt (GG t) * sqrt (GG t) = GG t) by (apply sqrt_sqrt, ip_pos).
  set (ds := sqrt (GG s)) in *. set (dt := sqrt (GG t)) in *.
  assert (B3 := rho_B3 s t ltac:(lia)). assert (At := al_range t). set (r := rho s t) in *.
  destruct (Req_dec (1 - al t) 0) as [E|E].
  - rewrite E in *. assert (R0 : r = 0) by nra. rewrite R0 in *. unfold Rdiv. lra.
  - assert (Z := Rle_0_sqr ((1 - al t) * dt - r * ds)). unfold Rsqr in Z.
    assert (I : 0 < / (1 - al t)) by (apply Rinv_0_lt_compat; lra).
    assert (Z2 : 0 <= / (1 - al t) * (((1 - al t) * dt - r * ds) * ((1 - al t) * dt - r * ds))) by (apply Rmult_le_pos; lra).
    replace (/ (1 - al t) * (((1 - al t) * dt - r * ds) * ((1 - al t) * dt - r * ds)))
      with ((1 - al t) * (dt * dt) - 2 * r * (ds * dt) + r * r / (1 - al t) * (ds * ds)) in Z2 by (field; exact E).
    rewrite D1, D2 in Z2. lra.
Qed.

Lemma f_mono : forall s t, (s < t)%nat -> f (y t) <= f (y s).
Proof.
  intros s t L. apply (orth_min f grad low). ips. rewrite !Oy by lia. ring.
Qed.

Theorem process_additive : forall (W : nat -> R -> Prop) (x : R) (N : nat),
  potential f grad y W -> W 0%nat x -> W N (x * En_add P k N).
Proof.
  intros W x N [W1 [W2 W3]] W0. destruct (Theta_eq P HP) as [_ T1].
  destruct (additive_scalar P N al GG (fun t => f (y t)) rho W HP al_range
    rho_pos rho_sym rho_B1 rho_B2 rho_B3 pairgain1 pairgain2 f_mono W1 W2 W3 (INR k) x) as [Sg [Q1 Q2]].
  - apply (a_sum grad e k He y Ogg).
  - exact W0.
  - apply W2 with (1 := Q1). apply Rmult_le_compat_l; [apply (W3 _ _ W0)|]. unfold En_add.
    fold (Kf P). set (A := INR N - 8/5 * Kf P * INR k - 3/4) in *.
    assert (LE : - Sg <= - A / Theta P).
    { apply Rmult_le_reg_l with (Theta P); [lra|].
      replace (Theta P * (- A / Theta P)) with (- A) by (field; lra). lra. }
    destruct (Rle_lt_or_eq_dec _ _ LE) as [LT|EQ].
    + apply Rlt_le, exp_increasing. exact LT.
    + rewrite EQ. lra.
Qed.

(* f(y_N) - f(ystar), with z0 any point orthogonal to all gradients *)
Theorem process_additive_min : forall ystar z0 : H,
  (forall u, f ystar <= f u) -> (forall t, ip (grad (y t)) z0 = 0) ->
  forall N, f (y N) - f ystar <=
    (f (y 0%nat) - f ystar + / 2 * ip (sub ystar z0) (sub ystar z0)) * En_add P k N.
Proof.
  intros ystar z0 Hmin Oz0 N.
  apply (potential_transfer f grad low y Ogg Oy ystar z0 Hmin Oz0).
  intros W x PW W0. apply process_additive; assumption.
Qed.
End ProcessAdd.

(* ------------------------------------------------------------------ *)
(* Proposition additive                                                *)
(* ------------------------------------------------------------------ *)

Lemma additive_upp :
  forall (X H : IPS) (C : X -> Prop) (r : X -> R) (K : X -> H) (Ks : H -> X) (b : H)
         (xm : H -> X) (xh : nat -> X) (y : nat -> H) (B : H -> H)
         (e : nat -> H) (k : nat) (P : R),
  linop K -> adjoint K Ks -> strongly_convex_on C r 0 ->
  model_minimizer C r Ks xm -> algorithm C r K Ks b xm xh y ->
  linear B -> upper_bound (fD r Ks b xm) (gfD K b xm) B ->
  1 <= P -> orthonormal e k ->
  (forall u, (forall i, (i < k)%nat -> ip (e i) u = 0) -> ip u (B u) <= (P - 1) * ip u u) ->
  forall N : nat,
  let g := gap r K Ks b xm xh y in
  let Dd := D r Ks b xm in
  g N <= g 0%nat * En_add P k N /\
  (forall ystar, (forall u, Dd u <= Dd ystar) ->
     Dd ystar - Dd (y N) <= 2 * (Dd ystar - Dd (y 0%nat)) * En_add P k N).
Proof.
  intros X H C r K Ks b xm xh y B e k P Kl Ka Sc0 Hx Al Bl upp HP He Ho N g Dd.
  assert (low : lower_bound (fD r Ks b xm) (gfD K b xm)) by (eapply fD_lower; eauto).
  assert (Ogg := orth_gg C r K Ks b xm xh y Al B Bl upp).
  assert (Oy := orth_y C r K Ks b xm xh y Al B Bl upp).
  split.
  - exact (process_additive _ _ B Bl low upp e k P HP He Ho y Ogg Oy _ (g 0%nat) N
      (gap_potential C r K Ks b xm Kl Ka Hx xh y Al Sc0 B Bl upp) (Rle_refl _)).
  - intros ystar Hs.
    assert (Hmin : forall u, fD r Ks b xm ystar <= fD r Ks b xm u)
      by (intro u; unfold fD; specialize (Hs u); unfold Dd in Hs; lra).
    assert (R1 := process_additive_min _ _ B Bl low upp e k P HP He Ho y Ogg Oy ystar (y 0%nat)
      Hmin (fun t => Oy t 0%nat ltac:(lia)) N).
    assert (DS := dual_start C r K Ks b xm Ka Hx y B Bl upp ystar Hs).
    unfold fD in R1. fold Dd in R1, DS.
    replace (Dd ystar - Dd (y N)) with (- Dd (y N) - - Dd ystar) by ring.
    apply Rle_trans with (1 := R1). apply Rmult_le_compat_r; [apply Rlt_le, exp_pos|]. lra.
Qed.

(* Proposition additive under assumption (A), hypotheses as in main_A *)
Theorem additive_A :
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
  g N <= g 0%nat * En_add P k N /\
  (forall ystar, (forall u, Dd u <= Dd ystar) ->
     Dd ystar - Dd (y N) <= 2 * (Dd ystar - Dd (y 0%nat)) * En_add P k N).
Proof.
  intros X H C r K Ks b xm xh y gpsi B e k P Kl Ka Sc0 Hx Dp Bl Bs _ HA Al HP He Hout N.
  assert (upp := upper_of_A C r K Ks b xm Ka Hx gpsi B Dp Bl Bs HA).
  assert (Ho : forall u, (forall i, (i < k)%nat -> ip (e i) u = 0) -> ip u (B u) <= (P - 1) * ip u u).
  { intros u Hu. assert (Q := Hout u Hu). rewrite ip_add_r in Q. lra. }
  exact (additive_upp X H C r K Ks b xm xh y B e k P Kl Ka Sc0 Hx Al Bl upp HP He Ho N).
Qed.

(* the same for mu-strongly convex r, where (A) holds with B = (1/mu) K K^* *)
Theorem additive_strongly_convex :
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
  g N <= g 0%nat * En_add P k N /\
  (forall ystar, (forall u, Dd u <= Dd ystar) ->
     Dd ystar - Dd (y N) <= 2 * (Dd ystar - Dd (y 0%nat)) * En_add P k N).
Proof.
  intros X H C r K Ks b xm mu xh y e k P Kl Ka Hmu Sc Hx Al HP He Hout N.
  assert (Sc0 := sc_weaken X C r mu ltac:(lra) Sc).
  set (B := fun u => smul (/ mu) (K (Ks u))).
  assert (Bl : linear B) by (apply B_linear; assumption).
  assert (upp : upper_bound (fD r Ks b xm) (gfD K b xm) B) by (eapply fD_upper; eauto).
  assert (Ho : forall u, (forall i, (i < k)%nat -> ip (e i) u = 0) -> ip u (B u) <= (P - 1) * ip u u).
  { intros u Hu. assert (Q := Hout u Hu). unfold B. rewrite ip_smul_r, (ip_sym _ u), Ka. lra. }
  exact (additive_upp X H C r K Ks b xm xh y B e k P Kl Ka Sc0 Hx Al Bl upp HP He Ho N).
Qed.

Theorem additive_gen :
  forall (H : IPS) (f : H -> R) (grad A : H -> H)
         (e : nat -> H) (k : nat) (P : R) (y : nat -> H) (ystar : H),
  has_gradient f grad ->
  linear A -> symmetric A -> (forall u, ip u u <= ip u (A u)) ->
  convex (fun u => f u - / 2 * ip u u) ->
  convex (fun u => / 2 * ip u (A u) - f u) ->
  orthonormal e k ->
  (forall u, (forall i, (i < k)%nat -> ip (e i) u = 0) -> ip u (A u) <= P * ip u u) ->
  1 <= P ->
  subspace_method f grad y ->
  (forall u, f ystar <= f u) ->
  forall N : nat, f (y N) - f ystar <= 2 * (f zero - f ystar) * En_add P k N.
Proof.
  intros H f grad A e k P y ystar Df Al As _ C1 C2 He Hout HP M Hmin N.
  assert (low := lower_of_convex f grad Df C1).
  assert (upp := upper_of_convex f grad A Df Al As C2).
  assert (Bl := shift_linear A Al).
  assert (Ho : forall u, (forall i, (i < k)%nat -> ip (e i) u = 0) ->
     ip u (sub (A u) u) <= (P - 1) * ip u u).
  { intros u Hu. assert (Q := Hout u Hu). ips. lra. }
  assert (Ga := minimizer_galerkin f grad _ y Bl upp M).
  assert (R1 := process_additive_min f grad _ Bl low upp e k P HP He Ho y
    (fun t j Hj => proj2 (Ga t) j Hj) (galerkin_orth grad y Ga) ystar zero Hmin (fun t => ip_zero_r _) N).
  rewrite (galerkin_start grad y Ga) in R1.
  apply Rle_trans with (1 := R1). apply Rmult_le_compat_r; [apply Rlt_le, exp_pos|].
  assert (S := strong_convexity f grad low ystar zero).
  assert (G0 : ip (grad ystar) (sub zero ystar) = 0).
  { apply (line_min f grad _ Bl upp). intro s. apply Hmin. }
  rewrite G0 in S. revert S. ips. lra.
Qed.

(* the factor of k is at most 2 for P >= 3 *)
Theorem additive_factor : forall P, 3 <= P -> 8/5 * (1 + Theta P / (2 * P)) <= 2.
Proof. exact Kf_le. Qed.

Print Assumptions additive_A.
Print Assumptions additive_strongly_convex.
Print Assumptions additive_gen.
