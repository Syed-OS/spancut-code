(* ==================================================================
   Second bound of E_k, exp (- (N - C_k) / sqrt P_k), and with it
   Theorem main and Corollary gen with the full E_k (minimum of both).

   Main results
     main_full_A, main_full_strongly_convex, gen_full

   The proof does not use determinants. The quotient of determinants p_t is
   the minimum of the quadratic form over v + S_t, computed by orthogonal
   projection; the operator is bounded by P (I + sum c_i e_i e_i^T) with
   c_i = lam_i / P - 1, and each rank one term changes the product of the
   p_t by a factor of at most 1 + c_i (pM_step, log_sum). The inequality of
   the means is replaced by exp x >= 1 + x.
   Additional hypotheses compared with the paper: none (here the e_i are
   eigenvectors with eigenvalues lam_i >= P, because C_k contains them).
   ================================================================== *)
Require Import Reals Lra Lia Psatz.
Require Import Outliers Gap.
Open Scope R_scope.

(* ------------------------------------------------------------------ *)
(* Orthogonal projection onto the span of the first t vectors           *)
(* ------------------------------------------------------------------ *)
Section Proj.
Context {H : IPS}.
Variable u : nat -> H.

Fixpoint pr (t : nat) (x : H) : H :=
  match t with
  | O => zero
  | S m => let w := sub (u m) (pr m (u m)) in add (pr m x) (smul (ip w x / ip w w) w)
  end.
Definition wv (t : nat) : H := sub (u t) (pr t (u t)).
Definition rr (t : nat) (x : H) : R := ip (pr t x) x.

Lemma pr_S : forall t x, pr (S t) x = add (pr t x) (smul (ip (wv t) x / ip (wv t) (wv t)) (wv t)).
Proof. reflexivity. Qed.

Lemma pr_span : forall t x, span u t (pr t x).
Proof.
  induction t; intro x; [apply span_zero|]. rewrite pr_S. apply span_add; [apply span_S, IHt|].
  apply span_smul. unfold wv, sub. apply span_add; [apply span_last|]. apply span_smul, span_S, IHt.
Qed.

Lemma wv_span : forall t, span u (S t) (wv t).
Proof.
  intro t. unfold wv, sub. apply span_add; [apply span_last|]. apply span_smul, span_S, pr_span.
Qed.

Lemma div_self : forall x w : H, ip w x / ip w w * ip w w = ip w x.
Proof.
  intros x w. destruct (Req_dec (ip w w) 0) as [E|E].
  - rewrite (ip_def _ _ E), !ip_zero_l. unfold Rdiv. ring.
  - field. exact E.
Qed.

Lemma pr_orth : forall t x j, (j < t)%nat -> ip (u j) (sub x (pr t x)) = 0.
Proof.
  induction t; intros x j Hj; [lia|].
  assert (E : forall z : H, ip z (sub x (pr (S t) x)) =
     ip z (sub x (pr t x)) - ip (wv t) x / ip (wv t) (wv t) * ip z (wv t)).
  { intro z. rewrite pr_S. ips. ring. }
  rewrite E. destruct (Nat.eq_dec j t) as [->|D].
  - set (kap := ip (wv t) x / ip (wv t) (wv t)).
    assert (U : u t = add (wv t) (pr t (u t))) by (unfold wv; apply vext; ips; ring).
    assert (O1 : ip (pr t (u t)) (sub x (pr t x)) = 0)
      by (apply (span_orth u t _ _ (pr_span t _)); intros; apply IHt; assumption).
    assert (O2 : ip (pr t (u t)) (wv t) = 0)
      by (apply (span_orth u t _ _ (pr_span t _)); intros; apply IHt; assumption).
    assert (O3 : ip (pr t x) (wv t) = 0)
      by (apply (span_orth u t _ _ (pr_span t _)); intros; apply IHt; assumption).
    rewrite U at 1 2. rewrite !ip_add, O1, O2.
    unfold sub at 1. rewrite ip_add_r, ip_smul_r, (ip_sym _ (wv t) (pr t x)), O3.
    unfold kap. rewrite Rplus_0_r, <- (div_self x (wv t)) at 1. ring.
  - rewrite IHt by lia. unfold wv. rewrite IHt by lia. ring.
Qed.

Lemma span_pr_orth : forall t x s, span u t s -> ip s (sub x (pr t x)) = 0.
Proof. intros t x s Hs. apply (span_orth u t _ _ Hs). intros; apply pr_orth; assumption. Qed.

Lemma pr_min : forall t s, span u t s -> ip (wv t) (wv t) <= ip (sub (u t) s) (sub (u t) s).
Proof.
  intros t s Hs. set (d := sub (pr t (u t)) s).
  assert (O : ip d (wv t) = 0).
  { apply span_pr_orth. unfold d, sub. apply span_add; [apply pr_span|apply span_smul, Hs]. }
  assert (E : sub (u t) s = add (wv t) d) by (unfold wv, d; apply vext; ips; ring).
  rewrite E. rewrite !ip_add, !ip_add_r, (ip_sym _ (wv t) d), O. assert (Z := ip_pos _ d). lra.
Qed.

Lemma rr_S : forall t x, rr (S t) x = rr t x + ip (wv t) x * ip (wv t) x / ip (wv t) (wv t).
Proof. intros. unfold rr. rewrite pr_S. ips. unfold Rdiv. ring. Qed.

Lemma rr_sq : forall t x, rr t x = ip (pr t x) (pr t x).
Proof.
  intros t x. unfold rr. assert (O := span_pr_orth t x _ (pr_span t x)).
  revert O. unfold sub. rewrite ip_add_r, ip_smul_r. lra.
Qed.

Lemma rr_range : forall t x, 0 <= rr t x <= ip x x.
Proof.
  intros t x. rewrite rr_sq. split; [apply ip_pos|].
  assert (Z := ip_pos _ (sub x (pr t x))). assert (E := rr_sq t x). unfold rr in E.
  revert Z. ips. rewrite (ip_sym _ x (pr t x)), E. lra.
Qed.
End Proj.

(* ------------------------------------------------------------------ *)
(* The inner products <u, M_j v>, M_j = I + sum_{i<j} c_i e_i e_i^T     *)
(* ------------------------------------------------------------------ *)
Section Tower.
Context {H : IPS}.
Variables (e : nat -> H) (c : nat -> R).
Hypothesis Hc : forall i, 0 <= c i.

Definition ipM (j : nat) (u v : H) : R := ip u v + rsum (fun i => c i * (ip (e i) u * ip (e i) v)) j.

Lemma ipM_ge : forall j u, ip u u <= ipM j u u.
Proof.
  intros j u. unfold ipM.
  assert (0 <= rsum (fun i => c i * (ip (e i) u * ip (e i) u)) j); [|lra].
  apply rsum_nonneg. intros. apply Rmult_le_pos; [apply Hc|apply Rle_0_sqr].
Qed.

Definition HM (j : nat) : IPS.
Proof.
  refine {| vec := H; zero := zero; add := add; smul := smul; ip := ipM j |}.
  - apply add_comm.
  - apply add_assoc.
  - apply add_zero.
  - apply add_opp.
  - apply smul_add.
  - apply smul_plus.
  - apply smul_mult.
  - apply smul_one.
  - intros u v. unfold ipM. rewrite (ip_sym _ u v). f_equal. apply rsum_ext. intros; ring.
  - intros u v w. unfold ipM. rewrite ip_add.
    rewrite (rsum_ext _ (fun i => c i * (ip (e i) u * ip (e i) w) + c i * (ip (e i) v * ip (e i) w))).
    + rewrite rsum_add. ring.
    + intros. rewrite ip_add_r. ring.
  - intros a u v. unfold ipM. rewrite ip_smul.
    rewrite (rsum_ext _ (fun i => a * (c i * (ip (e i) u * ip (e i) v)))).
    + rewrite rsum_scal. ring.
    + intros. rewrite ip_smul_r. ring.
  - intro u. apply Rle_trans with (2 := ipM_ge j u). apply ip_pos.
  - intros u E. apply ip_def. assert (Q := ipM_ge j u). assert (Z := ip_pos _ u). lra.
Defined.

Variable k : nat.
Hypothesis He : orthonormal e k.

Lemma ipM_e : forall j x, (j < k)%nat -> ipM j (e j) x = ip (e j) x.
Proof.
  intros j x Hj. unfold ipM. rewrite rsum_zero; [ring|]. intros i Hi.
  rewrite (He i j) by lia. destruct (Nat.eqb_spec i j); [lia|ring].
Qed.

Variable u : nat -> H.
Hypothesis Uorth : forall i j, i <> j -> ip (u i) (u j) = 0.

(* p j t = min { <u_t + s, M_j (u_t + s)> : s in S_t } *)
Definition wM (j t : nat) : H := @wv (HM j) u t.
Definition pM (j t : nat) : R := ipM j (wM j t) (wM j t).
Definition rM (j t : nat) : R := @rr (HM j) u t (e j).

Lemma span_HM : forall j (g : nat -> H) n (x : H), @span (HM j) g n x -> @span H g n x.
Proof.
  intros j g n x [d E]. exists d. rewrite E. clear E x.
  induction n; [reflexivity|]. simpl. simpl in IHn. rewrite IHn. reflexivity.
Qed.

Lemma HM_span : forall j (g : nat -> H) n (x : H), @span H g n x -> @span (HM j) g n x.
Proof.
  intros j g n x [d E]. exists d. rewrite E. clear E x.
  induction n; [reflexivity|]. simpl. simpl in IHn. rewrite IHn. reflexivity.
Qed.

Lemma wM_split : forall j t, exists s, span u t s /\ wM j t = add (u t) s.
Proof.
  intros j t. exists (@smul H (-1) (@pr (HM j) u t (u t))). split.
  - apply (@span_smul H). apply (span_HM j). apply (@pr_span (HM j)).
  - reflexivity.
Qed.

Lemma pM_ge_1 : forall j t, ip (u t) (u t) = 1 -> 1 <= pM j t.
Proof.
  intros j t U1. apply Rle_trans with (2 := ipM_ge j _). destruct (wM_split j t) as [s [Hs ->]].
  assert (O : ip s (u t) = 0) by (apply (span_orth u t _ _ Hs); intros; apply Uorth; lia).
  rewrite !ip_add, !ip_add_r, (ip_sym _ (u t) s), O, U1. assert (Z := ip_pos _ s). lra.
Qed.

Lemma pM_0 : forall t, ip (u t) (u t) = 1 -> pM 0 t <= 1.
Proof.
  intros t U1. assert (Q := @pr_min (HM 0) u t (@zero (HM 0)) (@span_zero (HM 0) u t)).
  apply Rle_trans with (1 := Q). simpl. unfold ipM. simpl. ips. rewrite U1. lra.
Qed.

Lemma rM_range : forall j t, (j < k)%nat -> 0 <= rM j t <= 1.
Proof.
  intros j t Hj. assert (Q := @rr_range (HM j) u t (e j)). simpl in Q.
  rewrite ipM_e, (He j j Hj Hj), Nat.eqb_refl in Q by exact Hj. exact Q.
Qed.

(* effect of a rank one update on the quotients of determinants *)
Lemma pM_step : forall j t, (j < k)%nat -> ip (u t) (u t) = 1 ->
  pM (S j) t <= pM j t * ((1 + c j * rM j (S t)) / (1 + c j * rM j t)).
Proof.
  intros j t Hj U1. assert (P1 := pM_ge_1 j t U1).
  assert (R0 := rM_range j t Hj). assert (C0 := Hc j).
  set (h := @pr (HM j) u t (e j) : H). set (w := wM j t).
  set (g := ip (e j) w). set (r := rM j t) in *. set (cc := c j) in *.
  assert (D : 0 < 1 + cc * r) by (assert (0 <= cc * r) by (apply Rmult_le_pos; lra); lra).
  assert (Hh : @span H u t h) by (apply (span_HM j); apply (@pr_span (HM j))).
  assert (E1 : ipM j h h = r) by (symmetry; exact (@rr_sq (HM j) u t (e j))).
  assert (E2 : ip (e j) h = r).
  { rewrite <- (ipM_e j h Hj). change (@ip (HM j) (e j) h = r). rewrite ip_sym. reflexivity. }
  assert (E3 : ipM j h w = 0) by exact (@span_pr_orth (HM j) u t (u t) h (HM_span j _ _ _ Hh)).
  assert (E4 : rM j (S t) = r + g * g / pM j t).
  { unfold rM. rewrite rr_S. fold (wM j t). fold w. fold (rM j t).
    change (@ip (HM j) w (e j)) with (ipM j w (e j)). change (@ip (HM j) w w) with (pM j t).
    assert (S1 : ipM j w (e j) = g).
    { change (@ip (HM j) w (e j) = g). rewrite ip_sym. exact (ipM_e j w Hj). }
    rewrite S1. reflexivity. }
  set (al := - (cc * g) / (1 + cc * r)).
  (* test vector w + al h *)
  destruct (wM_split j t) as [s [Hs Es]]. fold w in Es.
  set (s' := smul (-1) (add s (smul al h))).
  assert (Hs' : span u t s') by (apply span_smul, span_add; [exact Hs|apply span_smul, Hh]).
  assert (Q := @pr_min (HM (S j)) u t s' (HM_span (S j) _ _ _ Hs')).
  change (pM (S j) t <= ipM (S j) (sub (u t) s') (sub (u t) s')) in Q.
  assert (Es' : sub (u t) s' = add w (smul al h)) by (rewrite Es; unfold s'; apply vext; ips; ring).
  rewrite Es' in Q. apply Rle_trans with (1 := Q). rewrite E4.
  assert (E5 : ipM (S j) (add w (smul al h)) (add w (smul al h)) =
     pM j t + al * al * r + cc * ((g + al * r) * (g + al * r))).
  { assert (E6 : ipM j (add w (smul al h)) (add w (smul al h)) = pM j t + al * al * r).
    { assert (Z : @ip (HM j) (@add (HM j) w (@smul (HM j) al h)) (@add (HM j) w (@smul (HM j) al h))
         = @ip (HM j) w w + 2 * al * @ip (HM j) h w + al * al * @ip (HM j) h h).
      { rewrite !ip_add, !ip_add_r, !ip_smul, !ip_smul_r, (ip_sym (HM j) w h). ring. }
      change (ipM j (add w (smul al h)) (add w (smul al h)) = pM j t + 2 * al * ipM j h w + al * al * ipM j h h) in Z.
      rewrite Z, E3, E1. ring. }
    unfold ipM. simpl rsum. rewrite <- Rplus_assoc. fold (ipM j (add w (smul al h)) (add w (smul al h))).
    rewrite E6. rewrite !ip_add_r, !ip_smul_r, E2. fold g cc. ring. }
  rewrite E5. right. unfold al. field. split; lra.
Qed.

(* sum of the logarithms over a <= t < a + n *)
Lemma log_sum : forall a n, (forall t, (a <= t < a + n)%nat -> ip (u t) (u t) = 1) ->
  forall j, (j <= k)%nat ->
  rsum (fun t => ln (pM j (a + t))) n <= rsum (fun i => ln (1 + c i)) j.
Proof.
  intros a n U1. induction j; intro Hj.
  - simpl rsum at 2. apply Rle_trans with (rsum (fun _ => 0) n); [|rewrite rsum_const; lra].
    apply rsum_le. intros t Ht.
    assert (Q1 := pM_ge_1 0 (a+t) (U1 (a+t)%nat ltac:(lia))). assert (Q2 := pM_0 (a+t) (U1 (a+t)%nat ltac:(lia))).
    replace (pM 0 (a+t)) with 1 by lra. rewrite ln_1. apply Rle_refl.
  - specialize (IHj ltac:(lia)). simpl rsum at 2.
    assert (Pos : forall t, 0 < 1 + c j * rM j t).
    { intro t. assert (Q := rM_range j t ltac:(lia)). assert (C0 := Hc j).
      assert (0 <= c j * rM j t) by (apply Rmult_le_pos; lra). lra. }
    assert (Tel : forall m, (m <= n)%nat -> rsum (fun t => ln (pM (S j) (a + t))) m <=
       rsum (fun t => ln (pM j (a + t))) m + (ln (1 + c j * rM j (a + m)) - ln (1 + c j * rM j a))).
    { induction m; intro Hm; simpl; [rewrite Nat.add_0_r; lra|]. specialize (IHm ltac:(lia)).
      assert (Ut := U1 (a+m)%nat ltac:(lia)).
      assert (Q := pM_step j (a+m) ltac:(lia) Ut).
      assert (Q1 := pM_ge_1 (S j) (a+m) Ut). assert (Q2 := pM_ge_1 j (a+m) Ut).
      assert (Pa := Pos (a+m)%nat). assert (Pb := Pos (S (a+m))).
      assert (L : ln (pM (S j) (a+m)) <= ln (pM j (a+m)) + (ln (1 + c j * rM j (S (a+m))) - ln (1 + c j * rM j (a+m)))).
      { apply Rle_trans with (ln (pM j (a+m) * ((1 + c j * rM j (S (a+m))) / (1 + c j * rM j (a+m))))).
        - destruct (Rle_lt_or_eq_dec _ _ Q) as [LT|EQ]; [apply Rlt_le, ln_increasing; lra|rewrite EQ; lra].
        - unfold Rdiv. assert (I : 0 < / (1 + c j * rM j (a+m))) by (apply Rinv_0_lt_compat; lra).
          rewrite ln_mult, ln_mult, ln_Rinv; try lra; try (apply Rmult_lt_0_compat; assumption). }
      replace (a + S m)%nat with (S (a+m)) by lia. lra. }
    specialize (Tel n (le_n n)).
    assert (Ra := rM_range j a ltac:(lia)). assert (Rn := rM_range j (a+n) ltac:(lia)). assert (C0 := Hc j).
    assert (L1 : ln (1 + c j * rM j (a+n)) <= ln (1 + c j)).
    { assert (LE : 1 + c j * rM j (a+n) <= 1 + c j) by nra.
      destruct (Rle_lt_or_eq_dec _ _ LE) as [LT|EQ]; [apply Rlt_le, ln_increasing; [apply Pos|exact LT]|rewrite EQ; lra]. }
    assert (L2 : 0 <= ln (1 + c j * rM j a)).
    { rewrite <- ln_1. assert (LE : 1 <= 1 + c j * rM j a) by (assert (0 <= c j * rM j a) by (apply Rmult_le_pos; lra); lra).
      destruct (Rle_lt_or_eq_dec _ _ LE) as [LT|EQ]; [apply Rlt_le, ln_increasing; lra|rewrite <- EQ; lra]. }
    lra.
Qed.
End Tower.

(* ------------------------------------------------------------------ *)
(* Second bound of E_k: exp (- (N - C_k) / sqrt P),                     *)
(* C_k = 1/2 sum_{i<k} log (lam i / P)                                  *)
(* ------------------------------------------------------------------ *)
Definition Ck (lam : nat -> R) (P : R) (k : nat) : R := / 2 * rsum (fun i => ln (lam i / P)) k.

Section Second.
Context {H : IPS}.
Variables (f : H -> R) (grad B : H -> H).
Hypothesis Blin : linear B.
Hypothesis low : lower_bound f grad.
Hypothesis upp : upper_bound f grad B.
Variables (e : nat -> H) (lam : nat -> R) (k : nat) (P : R).
Hypothesis HP : 1 <= P.
Hypothesis He : orthonormal e k.
(* quadratic form of A = I + B bounded by the one with eigenvalues
   lam i on e i and P on the complement *)
Hypothesis Hlam : forall i, (i < k)%nat -> P <= lam i.
Hypothesis Hform : forall u, ip u u + ip u (B u) <=
  P * ip u u + rsum (fun i => (lam i - P) * (ip (e i) u * ip (e i) u)) k.
Variable y : nat -> H.
Hypothesis Oy : forall t j, (j <= t)%nat -> ip (grad (y t)) (y j) = 0.
(* u is an orthogonal family that contains the normalized gradients from index a on *)
Variables (u : nat -> H) (a : nat).
Hypothesis Uorth : forall i j, i <> j -> ip (u i) (u j) = 0.
Hypothesis Uv : forall t, u (a + t)%nat = v grad y t.

Definition cf (i : nat) : R := if Nat.ltb i k then lam i / P - 1 else 0.

Lemma cf_pos : forall i, 0 <= cf i.
Proof.
  intro i. unfold cf. destruct (Nat.ltb_spec i k) as [L|L]; [|lra].
  assert (Q := Hlam i L). assert (1 <= lam i / P); [|lra].
  apply Rmult_le_reg_r with P; [lra|]. replace (lam i / P * P) with (lam i) by (field; lra). lra.
Qed.

Lemma form_le : forall x, ip x x + ip x (B x) <= P * ipM e cf k x x.
Proof.
  intro x. apply Rle_trans with (1 := Hform x). unfold ipM. rewrite Rmult_plus_distr_l, <- rsum_scal.
  apply Rplus_le_compat_l. right. apply rsum_ext. intros i Hi. unfold cf.
  destruct (Nat.ltb_spec i k); [|lia]. field. lra.
Qed.

Let q (t : nat) : R := P * pM e cf cf_pos u k (a + t).

(* gain with the quotient q_t of determinants *)
Lemma gain_q : forall t, 0 < G grad y t ->
  1 <= q t /\ G grad y t / (2 * q t) <= f (y t) - f (y (S t)).
Proof.
  intros t Gt. set (d := sqrt (G grad y t)).
  assert (D2 : d * d = G grad y t) by (apply sqrt_sqrt; lra).
  assert (D0 : 0 < d) by (apply sqrt_lt_R0; exact Gt).
  assert (U1 : ip (u (a + t)%nat) (u (a + t)%nat) = 1).
  { rewrite Uv. unfold v. ips. fold (G grad y t). fold d. rewrite <- D2. field. lra. }
  assert (P1 := pM_ge_1 e cf cf_pos u Uorth k (a + t) U1).
  assert (Q1 : 1 <= q t) by (unfold q; nra). split; [exact Q1|].
  set (w := wM e cf cf_pos u k (a + t)).
  assert (W1 : ip w w + ip w (B w) <= q t) by exact (form_le w).
  destruct (wM_split e cf cf_pos u k (a + t)) as [s [Hs Es]]. fold w in Es.
  assert (S1 : forall j, (a + t <= j)%nat -> ip s (u j) = 0).
  { intros j Hj. apply (span_orth u (a + t) _ _ Hs). intros; apply Uorth; lia. }
  assert (I1 : ip (grad (y t)) w = d).
  { rewrite ip_sym. change (grad (y t)) with (g grad y t). rewrite g_v, <- Uv. fold d.
    rewrite Es, ip_add, U1, S1 by lia. ring. }
  assert (I2 : ip (grad (y (S t))) w = 0).
  { rewrite ip_sym. change (grad (y (S t))) with (g grad y (S t)). rewrite g_v, <- Uv.
    rewrite Es, ip_add, S1, Uorth by lia. ring. }
  assert (C := coc f grad B Blin low upp (y t) (y (S t)) w (d / q t)).
  assert (E0 : ip (grad (y (S t))) (sub (y t) (y (S t))) = 0) by (ips; rewrite !Oy by lia; ring).
  rewrite E0 in C. unfold sub in C. rewrite ip_add, ip_smul, I1, I2 in C.
  assert (E1 : / 2 * (d / q t * (d / q t)) * (ip w w + ip w (B w)) <= / 2 * (d / q t * (d / q t)) * q t).
  { apply Rmult_le_compat_l; [|exact W1]. assert (Z := Rle_0_sqr (d / q t)). unfold Rsqr in Z. lra. }
  replace (/ 2 * (d / q t * (d / q t)) * q t) with (d * d / (2 * q t)) in E1 by (field; lra).
  replace (G grad y t / (2 * q t)) with (d / q t * d - d * d / (2 * q t)) by (rewrite <- D2; field; lra).
  lra.
Qed.

Section W.
Variable W : nat -> R -> Prop.
Hypothesis PW : potential f grad y W.
Let W_step := proj1 PW.
Let W_up := proj1 (proj2 PW).
Let W_pos := proj2 (proj2 PW).

Lemma W_mono : forall n t x, W t x -> W (t + n)%nat x.
Proof.
  induction n; intros t x Hw; [rewrite Nat.add_0_r; exact Hw|].
  rewrite Nat.add_succ_r. apply (W_up _ _ _ (W_step _ _ 0 ltac:(lra) (IHn t x Hw))).
  assert (Q : f (y (S (t + n))) <= f (y (t + n)%nat)).
  { apply (orth_min f grad low). ips. rewrite !Oy by lia. ring. }
  lra.
Qed.

Lemma q_step : forall t x, 0 < G grad y t -> W t x -> W (S t) (x * exp (- / sqrt (q t))).
Proof.
  intros t x Gt Hw. destruct (gain_q t Gt) as [Q1 Q2].
  set (sq := sqrt (q t)). assert (S2 : sq * sq = q t) by (apply sqrt_sqrt; lra).
  assert (S1 : 1 <= sq) by (rewrite <- sqrt_1; apply sqrt_le_1; lra).
  assert (I1 : 0 < / sq) by (apply Rinv_0_lt_compat; lra).
  assert (I2 : / sq <= 1) by (rewrite <- Rinv_1; apply Rinv_le_contravar; lra).
  apply (W_up _ _ _ (W_step t x (/ sq) ltac:(lra) Hw)).
  replace (/ 2 * (/ sq * / sq) * G grad y t) with (G grad y t / (2 * q t)) by (rewrite <- S2; field; lra).
  assert (X0 := W_pos _ _ Hw). assert (Z := exp_ineq1_le (- / sq)).
  assert (x * (1 - / sq) <= x * exp (- / sq)) by (apply Rmult_le_compat_l; lra). lra.
Qed.

Lemma q_steps : forall N x, (forall t, (t < N)%nat -> 0 < G grad y t) -> W 0%nat x ->
  W N (x * exp (- rsum (fun t => / sqrt (q t)) N)).
Proof.
  induction N; intros x HGt Hw.
  - simpl. rewrite Ropp_0, exp_0, Rmult_1_r. exact Hw.
  - assert (Q := q_step N _ (HGt N ltac:(lia)) (IHN x (fun t Ht => HGt t ltac:(lia)) Hw)).
    rewrite Rmult_assoc, <- exp_plus, <- Ropp_plus_distr in Q. exact Q.
Qed.

(* 1/sqrt(q) >= (1 - 1/2 log (q/P)) / sqrt P *)
Lemma inv_sqrt_ge : forall z, 0 < z -> (1 - / 2 * ln z) / sqrt P <= / sqrt (P * z).
Proof.
  intros z Hz. rewrite sqrt_mult by lra. assert (S1 : 0 < sqrt P) by (apply sqrt_lt_R0; lra).
  assert (S2 : 0 < sqrt z) by (apply sqrt_lt_R0; lra).
  rewrite Rinv_mult. unfold Rdiv. rewrite Rmult_comm.
  apply Rmult_le_compat_l; [apply Rlt_le, Rinv_0_lt_compat; exact S1|].
  assert (E : / 2 * ln z = ln (sqrt z)).
  { rewrite <- (sqrt_sqrt z) at 1 by lra. rewrite ln_mult by assumption. lra. }
  rewrite E, <- (exp_ln (/ sqrt z)) by (apply Rinv_0_lt_compat; exact S2).
  rewrite ln_Rinv by exact S2. apply exp_ineq1_le.
Qed.

Theorem second_rate : forall N x, W 0%nat x -> W N (x * exp (- (INR N - Ck lam P k) / sqrt P)).
Proof.
  intros N x Hw. assert (X0 := W_pos _ _ Hw).
  assert (S1 : 0 < sqrt P) by (apply sqrt_lt_R0; lra).
  assert (Dec : (forall t, (t < N)%nat -> 0 < G grad y t) \/ exists t, (t < N)%nat /\ G grad y t = 0).
  { clear Hw. induction N; [left; intros; lia|]. destruct IHN as [A|[t [T1 T2]]].
    - destruct (Req_dec (G grad y N) 0) as [E|E]; [right; exists N; split; [lia|exact E]|].
      left. intros t Ht. destruct (Nat.eq_dec t N) as [->|D]; [|apply A; lia].
      assert (Z := G_pos grad y N). lra.
    - right. exists t. split; [lia|exact T2]. }
  destruct Dec as [Pos|[t [Ht Zt]]].
  - apply (W_up _ _ _ (q_steps N x Pos Hw)). apply Rmult_le_compat_l; [exact X0|].
    assert (U1 : forall t, (a <= t < a + N)%nat -> ip (u t) (u t) = 1).
    { intros t Ht. replace t with (a + (t - a))%nat by lia. rewrite Uv.
      assert (Gt := Pos (t - a)%nat ltac:(lia)). unfold v. ips. fold (G grad y (t - a)).
      assert (D2 := sqrt_sqrt _ (Rlt_le _ _ Gt)). assert (D0 := sqrt_lt_R0 _ Gt).
      rewrite <- D2 at 3. field. lra. }
    assert (L := log_sum e cf cf_pos k He u Uorth a N U1 k (le_n k)).
    assert (E : rsum (fun i => ln (1 + cf i)) k = 2 * Ck lam P k).
    { unfold Ck. rewrite <- Rmult_assoc, Rinv_r, Rmult_1_l by lra. apply rsum_ext. intros i Hi.
      unfold cf. destruct (Nat.ltb_spec i k); [|lia]. f_equal. ring. }
    rewrite E in L.
    assert (S : (INR N - Ck lam P k) / sqrt P <= rsum (fun t => / sqrt (q t)) N).
    { apply Rle_trans with (rsum (fun t => / sqrt P * (1 + (- / 2) * ln (pM e cf cf_pos u k (a + t)))) N).
      - rewrite rsum_scal, rsum_add, rsum_const, rsum_scal. unfold Rdiv. rewrite Rmult_comm.
        apply Rmult_le_compat_l; [apply Rlt_le, Rinv_0_lt_compat; exact S1|]. lra.
      - apply rsum_le. intros t Ht. unfold q.
        assert (P1 := pM_ge_1 e cf cf_pos u Uorth k (a + t) (U1 (a+t)%nat ltac:(lia))).
        eapply Rle_trans; [|apply inv_sqrt_ge; lra]. right. unfold Rdiv. ring. }
    assert (LE : - rsum (fun t => / sqrt (q t)) N <= - (INR N - Ck lam P k) / sqrt P)
      by (unfold Rdiv in *; rewrite Ropp_mult_distr_l_reverse; lra).
    destruct (Rle_lt_or_eq_dec _ _ LE) as [LT|EQ]; [apply Rlt_le, exp_increasing; exact LT|rewrite EQ; lra].
  - (* a gradient vanishes: theta = 1 gives gamma = 0 *)
    assert (Hwt := W_mono t 0%nat x Hw). simpl in Hwt.
    assert (Q := W_step t x 1 ltac:(lra) Hwt). rewrite Zt in Q.
    assert (Fm : f (y (S t)) <= f (y t)).
    { apply (orth_min f grad low). ips. rewrite !Oy by lia. ring. }
    assert (Q0 : W (S t) 0) by (apply (W_up _ _ _ Q); lra).
    assert (QN := W_mono (N - S t) (S t) 0 Q0). replace (S t + (N - S t))%nat with N in QN by lia.
    apply (W_up _ _ _ QN). apply Rmult_le_pos; [exact X0|apply Rlt_le, exp_pos].
Qed.
End W.
End Second.

(* the bound on the quadratic form from the eigenvectors *)
Lemma form_of_eigen : forall (H : IPS) (A : H -> H) (e : nat -> H) (lam : nat -> R) k P,
  linear A -> symmetric A -> orthonormal e k ->
  (forall i, (i < k)%nat -> A (e i) = smul (lam i) (e i)) ->
  (forall u, (forall i, (i < k)%nat -> ip (e i) u = 0) -> ip u (A u) <= P * ip u u) ->
  forall u, ip u (A u) <= P * ip u u + rsum (fun i => (lam i - P) * (ip (e i) u * ip (e i) u)) k.
Proof.
  intros H A e lam k P [A1 A2] As O Eig Hout u.
  set (c := fun i => ip (e i) u). set (w := lincomb c e k). set (z := compl e k u).
  assert (E : u = add w z) by (unfold z, compl; apply vext; fold c; fold w; ips; ring).
  assert (Oz : forall i, (i < k)%nat -> ip (e i) z = 0) by (intros; apply compl_orth; assumption).
  assert (Q := Hout z Oz).
  assert (A0 : A zero = zero).
  { assert (Z : @zero H = smul 0 zero) by (apply vext; ips; ring). rewrite Z, A2. apply vext. ips. ring. }
  assert (Aw : forall x, ip (A w) x = rsum (fun i => c i * lam i * ip (e i) x) k).
  { intro x. unfold w. assert (R : forall m, (m <= k)%nat ->
       ip (A (lincomb c e m)) x = rsum (fun i => c i * lam i * ip (e i) x) m).
    { induction m; intro L; simpl; [rewrite A0; apply ip_zero_l|].
      rewrite A1, A2, Eig by lia. ips. rewrite IHm by lia. ring. }
    apply R. lia. }
  assert (Awz : ip (A w) z = 0) by (rewrite Aw; apply rsum_zero; intros i Hi; rewrite Oz by exact Hi; ring).
  assert (wz : ip w z = 0) by (unfold w; rewrite ip_lincomb; apply rsum_zero; intros i Hi; rewrite Oz by exact Hi; ring).
  assert (ew : forall i, (i < k)%nat -> ip (e i) w = c i) by (intros; apply ip_e_lincomb; assumption).
  assert (Aww : ip (A w) w = rsum (fun i => lam i * (c i * c i)) k).
  { rewrite Aw. apply rsum_ext. intros i Hi. rewrite ew by exact Hi. ring. }
  assert (ww : ip w w = rsum (fun i => c i * c i) k).
  { unfold w at 1. rewrite ip_lincomb. apply rsum_ext. intros i Hi. rewrite ew by exact Hi. ring. }
  assert (E1 : ip u (A u) = ip (A w) w + ip z (A z)).
  { rewrite E, A1. ips. rewrite <- (As w w), <- (As w z), (ip_sym _ z (A w)), Awz. ring. }
  assert (E2 : ip u u = ip w w + ip z z) by (rewrite E; ips; rewrite (ip_sym _ z w), wz; ring).
  rewrite E1, E2, Aww, ww.
  rewrite (rsum_ext (fun i => (lam i - P) * (ip (e i) u * ip (e i) u))
     (fun i => lam i * (c i * c i) + (- P) * (c i * c i))) by (intros; unfold c; ring).
  rewrite rsum_add, rsum_scal. lra.
Qed.

(* ------------------------------------------------------------------ *)
(* Theorem main and Corollary gen with E_k(N) as in the paper           *)
(* ------------------------------------------------------------------ *)
Definition Ek (lam : nat -> R) (P : R) (k N : nat) : R :=
  Rmin (exp (- (INR N - 2 * INR k - / 2) / Theta P)) (exp (- (INR N - Ck lam P k) / sqrt P)).

Lemma Ek_pos : forall lam P k N, 0 < Ek lam P k N.
Proof. intros. unfold Ek. apply Rmin_glb_lt; apply exp_pos. Qed.

(* x <= c a and x <= c b give x <= c min(a,b) *)
Lemma le_min : forall x c a b, x <= c * a -> x <= c * b -> x <= c * Rmin a b.
Proof. intros x c a b A B. unfold Rmin. destruct (Rle_dec a b); assumption. Qed.

(* e_0..e_{k-1} are orthonormal eigenvectors of A with eigenvalues lam i >= P,
   and <u, A u> <= P |u|^2 on their orthogonal complement *)
Definition outliers {H : IPS} (A : H -> H) (e : nat -> H) (lam : nat -> R) (k : nat) (P : R) : Prop :=
  orthonormal e k /\
  (forall i, (i < k)%nat -> A (e i) = smul (lam i) (e i) /\ P <= lam i) /\
  (forall u, (forall i, (i < k)%nat -> ip (e i) u = 0) -> ip u (A u) <= P * ip u u).

Theorem gen_full :
  forall (H : IPS) (f : H -> R) (grad A : H -> H)
         (e : nat -> H) (lam : nat -> R) (k : nat) (P : R) (y : nat -> H) (ystar : H),
  has_gradient f grad ->
  linear A -> symmetric A -> (forall u, ip u u <= ip u (A u)) ->
  convex (fun u => f u - / 2 * ip u u) ->
  convex (fun u => / 2 * ip u (A u) - f u) ->
  outliers A e lam k P -> 1 <= P ->
  subspace_method f grad y ->
  (forall u, f ystar <= f u) ->
  forall N : nat,
    f (y N) - f ystar <= (f zero - f ystar + / 2 * ip ystar ystar) * Ek lam P k N /\
    f (y N) - f ystar <= 2 * (f zero - f ystar) * Ek lam P k N.
Proof.
  intros H f grad A e lam k P y ystar Df Al As Age C1 C2 [He [Eig Hout]] HP M Hmin N.
  assert (low := lower_of_convex f grad Df C1).
  assert (upp := upper_of_convex f grad A Df Al As C2).
  assert (Bl := shift_linear A Al).
  assert (Ga := minimizer_galerkin f grad _ y Bl upp M).
  assert (Ogg := fun t j Hj => proj2 (Ga t) j Hj).
  assert (Oy := galerkin_orth grad y Ga).
  destruct (corollary_gen H f grad A e k P y ystar Df Al As Age C1 C2 He Hout HP M Hmin N) as [R1 _].
  assert (Fq := form_of_eigen H A e lam k P Al As He (fun i Hi => proj1 (Eig i Hi)) Hout).
  assert (Hf : forall u, ip u u + ip u (sub (A u) u) <=
     P * ip u u + rsum (fun i => (lam i - P) * (ip (e i) u * ip (e i) u)) k).
  { intro u. specialize (Fq u). ips. lra. }
  assert (R2 := potential_transfer f grad low y Ogg Oy ystar zero Hmin (fun t => ip_zero_r _) N _
    (fun W x PW W0 => second_rate f grad _ Bl low upp e lam k P HP He (fun i Hi => proj2 (Eig i Hi)) Hf y Oy
       (v grad y) 0 (v_orth grad y Ogg) (fun t => eq_refl) W PW N x W0)).
  rewrite (galerkin_start grad y Ga) in R2.
  replace (ip (sub ystar zero) (sub ystar zero)) with (ip ystar ystar) in R2 by (ips; ring).
  assert (R3 := le_min _ _ _ _ R1 R2). fold (Ek lam P k N) in R3. split; [exact R3|].
  apply Rle_trans with (1 := R3). apply Rmult_le_compat_r; [apply Rlt_le, Ek_pos|].
  assert (S := strong_convexity f grad low ystar zero).
  assert (G0 : ip (grad ystar) (sub zero ystar) = 0).
  { apply (line_min f grad _ Bl upp). intro s. apply Hmin. }
  rewrite G0 in S. revert S. ips. lra.
Qed.

(* Conclusion of Theorem main; g N is g_{N+1}, y N is y_{N+1} of the paper *)
Definition main_conclusion {X H : IPS} (C : X -> Prop) (r : X -> R) (K : X -> H) (Ks : H -> X) (b : H)
    (xm : H -> X) (xh : nat -> X) (y : nat -> H) (lam : nat -> R) (k : nat) (P : R) (N : nat) : Prop :=
  let g := gap r K Ks b xm xh y in
  let Dd := D r Ks b xm in
  (* g bounds the error *)
  (forall x, C x -> F r K b (xh N) - F r K b x <= g N) /\
  (* (rate) *)
  g N <= g 0%nat * Ek lam P k N /\
  forall ystar, (forall u, Dd u <= Dd ystar) ->
    (* (ratedual); z0 is any point of S_1 *)
    (forall z0, span (gens K b xm xh y) 1 z0 ->
       Dd ystar - Dd (y N) <= (Dd ystar - Dd (y 0%nat) + / 2 * ip (sub ystar z0) (sub ystar z0)) * Ek lam P k N) /\
    Dd ystar - Dd (y N) <= 2 * (Dd ystar - Dd (y 0%nat)) * Ek lam P k N /\
    (* (ratefree) *)
    ((2 * k < N)%nat -> g N <=
       2 * (INR k + 1) * P * (Dd ystar - Dd (y 0%nat)) * exp (- (INR N - 2 * INR k - 5 / 2) / Theta P)) /\
    (forall x, C x -> Dd ystar - Dd (y 0%nat) <= F r K b x - r (xm zero)) /\
    (* (relgap) *)
    (forall x eps, C x -> 0 < eps <= 1 ->
       INR N >= 2 * INR k + 5 / 2 + (sqrt (P / 2) + 1 / 2) * ln (2 * (INR k + 1) * P / eps) ->
       g N <= eps * (F r K b x - r (xm zero))).

Lemma main_full_upp :
  forall (X H : IPS) (C : X -> Prop) (r : X -> R) (K : X -> H) (Ks : H -> X) (b : H)
         (xm : H -> X) (xh : nat -> X) (y : nat -> H) (B : H -> H)
         (e : nat -> H) (lam : nat -> R) (k : nat) (P : R),
  linop K -> adjoint K Ks -> strongly_convex_on C r 0 ->
  model_minimizer C r Ks xm -> algorithm C r K Ks b xm xh y ->
  linear B -> symmetric B -> upper_bound (fD r Ks b xm) (gfD K b xm) B ->
  1 <= P -> outliers (fun u => add u (B u)) e lam k P ->
  forall N, main_conclusion C r K Ks b xm xh y lam k P N.
Proof.
  intros X H C r K Ks b xm xh y B e lam k P Kl Ka Sc0 Hx Al Bl Bs upp HP [He [Eig Hout]] N.
  unfold main_conclusion. set (g := gap r K Ks b xm xh y). set (Dd := D r Ks b xm).
  assert (low : lower_bound (fD r Ks b xm) (gfD K b xm)) by (eapply fD_lower; eauto).
  assert (Ho : forall u, (forall i, (i < k)%nat -> ip (e i) u = 0) -> ip u (B u) <= (P - 1) * ip u u).
  { intros u Hu. assert (Q := Hout u Hu). cbv beta in Q. rewrite ip_add_r in Q. lra. }
  destruct (main_upp C r K Ks b xm Kl Ka Hx xh y Al Sc0 B Bl upp e k P HP He Ho N) as [R0 [R1 [_ Rd]]].
  fold g Dd in R0, R1, Rd.
  assert (Ogg := orth_gg C r K Ks b xm xh y Al B Bl upp).
  assert (Oy := orth_y C r K Ks b xm xh y Al B Bl upp).
  assert (Il : linear (fun u => add u (B u))).
  { destruct Bl as [L1 L2]. split; intros; [rewrite L1|rewrite L2]; apply vext; ips; ring. }
  assert (Is : symmetric (fun u => add u (B u))) by (intros u w; ips; rewrite Bs; ring).
  assert (Fq := form_of_eigen H _ e lam k P Il Is He (fun i Hi => proj1 (Eig i Hi)) Hout).
  assert (Hf : forall u, ip u u + ip u (B u) <=
     P * ip u u + rsum (fun i => (lam i - P) * (ip (e i) u * ip (e i) u)) k).
  { intro u. specialize (Fq u). cbv beta in Fq. rewrite ip_add_r in Fq. exact Fq. }
  (* the orthogonal family: first the initial residual, then the gradients *)
  set (u := fun j => match j with O => gens K b xm xh y 0 | S t => v (gfD K b xm) y t end).
  assert (Ug : forall t, ip (gens K b xm xh y 0) (v (gfD K b xm) y t) = 0).
  { intro t. unfold v, g. rewrite ip_smul_r. unfold Outliers.g.
    rewrite (orth_gens C r K Ks b xm xh y Al B Bl upp t 0 ltac:(lia)). ring. }
  assert (Uo : forall i j, i <> j -> ip (u i) (u j) = 0).
  { intros i j Dij. destruct i as [|i]; destruct j as [|j]; [lia| | |]; unfold u.
    - apply Ug.
    - rewrite ip_sym. apply Ug.
    - apply v_orth; [exact Ogg|lia]. }
  assert (SR := fun W x PW W0 => second_rate _ _ B Bl low upp e lam k P HP He
     (fun i Hi => proj2 (Eig i Hi)) Hf y Oy u 1 Uo (fun t => eq_refl) W PW N x W0).
  split; [exact R0|]. split.
  { apply le_min; [exact R1|].
    exact (SR _ (g 0%nat) (gap_potential C r K Ks b xm Kl Ka Hx xh y Al Sc0 B Bl upp) (Rle_refl _)). }
  intros ystar Hs. destruct (Rd ystar Hs) as [D1 [D2 [D3 D4]]].
  assert (Hmin : forall w, fD r Ks b xm ystar <= fD r Ks b xm w)
    by (intro w; unfold fD; specialize (Hs w); unfold Dd in Hs; lra).
  assert (I : forall z0, span (gens K b xm xh y) 1 z0 ->
       Dd ystar - Dd (y N) <= (Dd ystar - Dd (y 0%nat) + / 2 * ip (sub ystar z0) (sub ystar z0)) * Ek lam P k N).
  { intros z0 Hz. apply le_min; [exact (D1 z0 Hz)|].
    assert (Q := potential_transfer _ _ low y Ogg Oy ystar z0 Hmin
      (fun t => orth_span C r K Ks b xm xh y Al B Bl upp t 0 z0 ltac:(lia) Hz) N _ SR).
    unfold fD in Q. fold Dd in Q. lra. }
  split; [exact I|].
  assert (DS := dual_start C r K Ks b xm Ka Hx y B Bl upp ystar Hs). fold Dd in DS.
  assert (E0 := Ek_pos lam P k N).
  assert (I2 : Dd ystar - Dd (y N) <= 2 * (Dd ystar - Dd (y 0%nat)) * Ek lam P k N).
  { apply Rle_trans with (1 := I (y 0%nat) (proj1 (proj1 (proj2 Al) 0%nat))).
    apply Rmult_le_compat_r; lra. }
  split; [exact I2|]. split; [exact D3|exact D4].
Qed.

(* Theorem main under assumption (A) *)
Theorem main_full_A :
  forall (X H : IPS) (C : X -> Prop) (r : X -> R) (K : X -> H) (Ks : H -> X) (b : H)
         (xm : H -> X) (xh : nat -> X) (y : nat -> H) (gpsi B : H -> H)
         (e : nat -> H) (lam : nat -> R) (k : nat) (P : R),
  linop K -> adjoint K Ks -> strongly_convex_on C r 0 ->
  model_minimizer C r Ks xm ->
  has_gradient (psi_dual r Ks xm) gpsi ->
  linear B -> symmetric B -> (forall u, 0 <= ip u (B u)) ->
  convex (fun u => / 2 * ip u (B u) - psi_dual r Ks xm u) ->
  algorithm C r K Ks b xm xh y ->
  1 <= P -> outliers (fun u => add u (B u)) e lam k P ->
  forall N, main_conclusion C r K Ks b xm xh y lam k P N.
Proof.
  intros X H C r K Ks b xm xh y gpsi B e lam k P Kl Ka Sc0 Hx Dp Bl Bs _ HA Al HP Ho.
  exact (main_full_upp X H C r K Ks b xm xh y B e lam k P Kl Ka Sc0 Hx Al Bl Bs
    (upper_of_A C r K Ks b xm Ka Hx gpsi B Dp Bl Bs HA) HP Ho).
Qed.

(* Theorem main for mu-strongly convex r, A = I + (1/mu) K K^* *)
Theorem main_full_strongly_convex :
  forall (X H : IPS) (C : X -> Prop) (r : X -> R) (K : X -> H) (Ks : H -> X) (b : H)
         (xm : H -> X) (mu : R) (xh : nat -> X) (y : nat -> H)
         (e : nat -> H) (lam : nat -> R) (k : nat) (P : R),
  linop K -> adjoint K Ks ->
  0 < mu -> strongly_convex_on C r mu ->
  model_minimizer C r Ks xm ->
  algorithm C r K Ks b xm xh y ->
  1 <= P -> outliers (fun u => add u (smul (/ mu) (K (Ks u)))) e lam k P ->
  forall N, main_conclusion C r K Ks b xm xh y lam k P N.
Proof.
  intros X H C r K Ks b xm mu xh y e lam k P Kl Ka Hmu Sc Hx Al HP Ho.
  apply (main_full_upp X H C r K Ks b xm xh y (fun u => smul (/ mu) (K (Ks u))) e lam k P Kl Ka
    (sc_weaken X C r mu (Rlt_le _ _ Hmu) Sc) Hx Al).
  - apply B_linear; assumption.
  - intros u w. rewrite ip_smul, ip_smul_r, Ka. f_equal. rewrite (ip_sym _ u (K (Ks w))), Ka. apply ip_sym.
  - eapply fD_upper; eauto.
  - exact HP.
  - exact Ho.
Qed.

Print Assumptions gen_full.
Print Assumptions main_full_A.
Print Assumptions main_full_strongly_convex.
