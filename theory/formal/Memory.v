(* ==================================================================
   Theorem mem: limited memory with q Ritz vectors and arbitrary resets.

   Main results
     mem_strongly_convex   r is mu-strongly convex
     mem_A                 r convex, assumption (A) with B = K K^T / mu
       each: certified gap, bound (memrate) for every k <= q with k = 0 or
       sigma_k > 0 and for every N, number of iterations
       3q + 1 + (2.6 sqrt(P_q) + 1) log (1/eps)
     interlacing           the (q+1)st Ritz value is at most sigma_{q+1}^2
     ritz_property         a vector of the space that is orthogonal to the
                           leading Ritz vectors has <u, K K^T u> <=
                           sigma_{q+1}^2 |u|^2
     dim_after_reset       at most q + 3 dimensions after a reset

   There is no additional hypothesis about the Ritz vectors: the definition
   leading_ritz is the usual one, and interlacing is proved. As in the other
   files the minimizers x(y), y_t, xh_{t+1} and the eigenvectors of K K^T are
   given. The index t stands for t+1 of the paper; K is G in the paper.
   ================================================================== *)
Require Import Reals Lra Lia Psatz.
Require Import Outliers Gap Spectrum.
Open Scope R_scope.

(* ------------------------------------------------------------------ *)
(* Finite dimensional subspaces: orthonormal families from generators,  *)
(* dimension and trace                                                  *)
(* ------------------------------------------------------------------ *)

Lemma rsum_app : forall f n m, rsum f (n + m) = rsum f n + rsum (fun j => f (n + j)%nat) m.
Proof.
  intros f n m; induction m; simpl; [rewrite Nat.add_0_r; ring|].
  rewrite Nat.add_succ_r. simpl. rewrite IHm. ring.
Qed.

Section Frames.
Context {H : IPS}.
Implicit Types u w : nat -> H.

(* normalized Gram-Schmidt vectors; zero if the generator is dependent *)
Definition nw (u : nat -> H) (j : nat) : H := smul (/ sqrt (ip (wv u j) (wv u j))) (wv u j).

Lemma nw_norm : forall u j, ip (nw u j) (nw u j) = 1 \/ nw u j = zero.
Proof.
  intros u j. unfold nw. destruct (Req_dec (ip (wv u j) (wv u j)) 0) as [E|E].
  - right. rewrite (ip_def _ _ E). apply vext. ips. ring.
  - left. assert (Z := ip_pos _ (wv u j)). assert (Q := sqrt_sqrt _ Z).
    assert (sqrt (ip (wv u j) (wv u j)) <> 0) by (intro Y; rewrite Y in Q; lra).
    ips. rewrite <- Q at 3. field. assumption.
Qed.

Lemma nw_le_1 : forall u j, 0 <= ip (nw u j) (nw u j) <= 1.
Proof. intros u j. destruct (nw_norm u j) as [E|E]; rewrite E; [lra|]. rewrite ip_zero_l. lra. Qed.

Lemma nw_sq : forall u j x, ip (nw u j) x * ip (nw u j) x = ip (wv u j) x * ip (wv u j) x / ip (wv u j) (wv u j).
Proof.
  intros u j x. unfold nw. rewrite ip_smul. destruct (Req_dec (ip (wv u j) (wv u j)) 0) as [E|E].
  - rewrite (ip_def _ _ E), !ip_zero_l. unfold Rdiv. ring.
  - assert (Z := ip_pos _ (wv u j)). assert (Q := sqrt_sqrt _ Z).
    assert (sqrt (ip (wv u j) (wv u j)) <> 0) by (intro Y; rewrite Y in Q; lra).
    set (sq := sqrt (ip (wv u j) (wv u j))) in *. rewrite <- Q. field. assumption.
Qed.

Lemma rr_sum : forall u n x, rr u n x = rsum (fun j => ip (nw u j) x * ip (nw u j) x) n.
Proof.
  intros u n x; induction n; simpl.
  - unfold rr. simpl. apply ip_zero_l.
  - rewrite rr_S, IHn, nw_sq. reflexivity.
Qed.

Lemma nw_span : forall u j, span u (S j) (nw u j).
Proof. intros. apply span_smul, wv_span. Qed.

Lemma nw_orth : forall u j s, span u j s -> ip s (nw u j) = 0.
Proof. intros u j s Hs. unfold nw. rewrite ip_smul_r. unfold wv. rewrite (span_pr_orth u j (u j) s Hs). ring. Qed.

Lemma pr_in : forall u n x, span u n x -> pr u n x = x.
Proof.
  intros u n x Hx. symmetry. apply vext. set (d := sub x (pr u n x)).
  assert (Hd : span u n d).
  { unfold d, sub. apply span_add; [exact Hx|]. apply span_smul, pr_span. }
  exact (span_pr_orth u n x d Hd).
Qed.

Lemma rr_in : forall u n x, span u n x -> rr u n x = ip x x.
Proof. intros. unfold rr. rewrite pr_in; auto. Qed.

Definition same_span (u : nat -> H) (n : nat) (u' : nat -> H) (n' : nat) : Prop :=
  forall x, span u n x <-> span u' n' x.

Lemma rr_same : forall u n u' n', same_span u n u' n' -> forall x, rr u n x = rr u' n' x.
Proof.
  intros u n u' n' E x. unfold rr. f_equal. apply vext. set (d := sub (pr u n x) (pr u' n' x)).
  assert (Hd : span u n d).
  { unfold d, sub. apply span_add; [apply pr_span|]. apply span_smul, E, pr_span. }
  assert (O1 := span_pr_orth u n x d Hd). assert (O2 := span_pr_orth u' n' x d (proj1 (E d) Hd)).
  unfold d at 2. revert O1 O2. ips. lra.
Qed.

(* dimension of the span of u_0..u_{n-1} *)
Definition dm (u : nat -> H) (n : nat) : R := rsum (fun j => ip (nw u j) (nw u j)) n.

Lemma nw_in : forall u n j, (j < n)%nat -> span u n (nw u j).
Proof. intros u n j L. apply span_mono with (S j); [lia|apply nw_span]. Qed.

Lemma dm_same : forall u n u' n', same_span u n u' n' -> dm u n = dm u' n'.
Proof.
  intros u n u' n' E. unfold dm.
  rewrite (rsum_ext (fun j => ip (nw u j) (nw u j))
    (fun j => rsum (fun l => ip (nw u' l) (nw u j) * ip (nw u' l) (nw u j)) n')).
  2:{ intros j Hj. rewrite <- rr_sum. symmetry. apply rr_in, E, nw_in, Hj. }
  rewrite rsum_swap. apply rsum_ext. intros l Hl.
  rewrite (rsum_ext _ (fun j => ip (nw u j) (nw u' l) * ip (nw u j) (nw u' l))).
  - rewrite <- rr_sum. apply rr_in, E, nw_in, Hl.
  - intros. rewrite (ip_sym _ (nw u' l)). reflexivity.
Qed.

(* concatenation of families *)
Definition app (u : nat -> H) (n : nat) (w : nat -> H) (j : nat) : H :=
  if Nat.ltb j n then u j else w (j - n)%nat.

Lemma app_l : forall u n w j, (j < n)%nat -> app u n w j = u j.
Proof. intros u n w j L. unfold app. destruct (Nat.ltb_spec j n); [reflexivity|lia]. Qed.
Lemma app_r : forall u n w j, app u n w (n + j)%nat = w j.
Proof.
  intros u n w j. unfold app. destruct (Nat.ltb_spec (n+j) n); [lia|]. f_equal. lia.
Qed.

Lemma pr_ext : forall u u' t, (forall j, (j < t)%nat -> u j = u' j) -> forall x, pr u t x = pr u' t x.
Proof.
  intros u u' t; induction t; intros E x; [reflexivity|]. rewrite !pr_S. unfold wv.
  rewrite <- (E t) by lia. rewrite !IHt by (intros; apply E; lia). reflexivity.
Qed.

Lemma nw_app_l : forall u n w j, (j < n)%nat -> nw (app u n w) j = nw u j.
Proof.
  intros u n w j L. unfold nw, wv. rewrite (pr_ext (app u n w) u j).
  - rewrite app_l by exact L. reflexivity.
  - intros i Hi. apply app_l. lia.
Qed.

Lemma lincomb_ext_g : forall c u u' n, (forall j, (j < n)%nat -> u j = u' j) -> lincomb c u n = lincomb c u' n.
Proof.
  intros c u u' n; induction n; intro E; simpl; [reflexivity|].
  rewrite E by lia. rewrite IHn; [reflexivity|]. intros; apply E; lia.
Qed.

Lemma span_app_l : forall u n w m x, span u n x -> span (app u n w) (n + m) x.
Proof.
  intros u n w m x [c ->]. apply span_mono with n; [lia|]. exists c.
  apply lincomb_ext_g. intros j Hj. symmetry. apply app_l, Hj.
Qed.

(* a subspace that contains the generators contains the span *)
Lemma span_incl : forall u n u' n', (forall j, (j < n)%nat -> span u' n' (u j)) ->
  forall x, span u n x -> span u' n' x.
Proof.
  intros u n u' n' G x [c ->]. induction n; simpl; [apply span_zero|].
  apply span_add; [apply IHn; intros; apply G; lia|]. apply span_smul, G. lia.
Qed.

Lemma span_app_r : forall u n w m x, span w m x -> span (app u n w) (n + m) x.
Proof.
  intros u n w m x Hx. apply (span_incl w m); [|exact Hx]. intros j Hj.
  rewrite <- (app_r u n w j). apply span_gen. lia.
Qed.

Lemma span_app_inv : forall u n w m x, span (app u n w) (n + m) x ->
  exists s z, span u n s /\ span w m z /\ x = add s z.
Proof.
  intros u n w m x [c ->]. induction m.
  - rewrite Nat.add_0_r. exists (lincomb c (app u n w) n), zero. split; [|split].
    + exists c. apply lincomb_ext_g. intros; apply app_l; assumption.
    + apply span_zero.
    + symmetry. apply add_zero.
  - rewrite Nat.add_succ_r. simpl. destruct IHm as [s [z [Hs [Hz E]]]]. rewrite E, app_r.
    exists s, (add z (smul (c (n+m)%nat) (w m))). split; [exact Hs|]. split.
    + apply span_add; [apply span_S, Hz|]. apply span_smul, span_last.
    + symmetry. apply add_assoc.
Qed.

(* a vector orthogonal to the previous ones, of norm 1 or 0, is kept *)
Lemma nw_new : forall u n, (ip (u n) (u n) = 1 \/ u n = zero) -> (forall s, span u n s -> ip s (u n) = 0) ->
  nw u n = u n.
Proof.
  intros u n N O. assert (E : wv u n = u n).
  { unfold wv. assert (Z : pr u n (u n) = zero).
    { apply ip_def. rewrite <- rr_sq. unfold rr. apply O, pr_span. }
    rewrite Z. apply vext. ips. ring. }
  unfold nw. rewrite E. destruct N as [N|N].
  - rewrite N, sqrt_1, Rinv_1. apply smul_one.
  - rewrite N. apply vext. ips. ring.
Qed.

(* sum over an orthonormal family of <e_i, x>^2, and of the defect *)
Variables (e : nat -> H) (k : nat).
Definition en (x : H) : R := rsum (fun i => ip (e i) x * ip (e i) x) k.

Lemma en_pos : forall x, 0 <= en x.
Proof. intro. apply rsum_nonneg. intros. apply Rle_0_sqr. Qed.

(* trace of P_S E *)
Definition tr (u : nat -> H) (n : nat) : R := rsum (fun j => en (nw u j)) n.

Lemma tr_rr : forall u n, tr u n = rsum (fun i => rr u n (e i)) k.
Proof.
  intros u n. unfold tr, en. rewrite rsum_swap. apply rsum_ext. intros i Hi.
  rewrite rr_sum. apply rsum_ext. intros. rewrite (ip_sym _ (e i)). reflexivity.
Qed.

Lemma tr_same : forall u n u' n', same_span u n u' n' -> tr u n = tr u' n'.
Proof. intros. rewrite !tr_rr. apply rsum_ext. intros. apply rr_same; assumption. Qed.

Lemma tr_pos : forall u n, 0 <= tr u n.
Proof. intros. apply rsum_nonneg. intros; apply en_pos. Qed.

Lemma tr_le : forall u n, orthonormal e k -> tr u n <= INR k.
Proof.
  intros u n O. rewrite tr_rr, <- (Rmult_1_r (INR k)), <- rsum_const. apply rsum_le. intros i Hi.
  assert (Q := proj2 (rr_range u n (e i))). rewrite (O i i Hi Hi), Nat.eqb_refl in Q. exact Q.
Qed.

Variable rho : R.
Definition Qd (u : nat -> H) (n : nat) : R := tr u n - rho * dm u n.

(* passing to a subspace S' of S: the discarded directions x satisfy
   |E x|^2 <= rho |x|^2 *)
Lemma Qd_sub : forall u n u' n',
  (forall x, span u' n' x -> span u n x) ->
  (forall x, span u n x -> (forall s, span u' n' s -> ip s x = 0) -> en x <= rho * ip x x) ->
  Qd u n <= Qd u' n'.
Proof.
  intros u n u' n' Sub Disc. set (z := app u' n' u).
  assert (Same : same_span u n z (n' + n)).
  { intro x. split.
    - apply span_app_r.
    - intro Hx. destruct (span_app_inv u' n' u n x Hx) as [s [t [Hs [Ht ->]]]].
      apply span_add; [apply Sub, Hs|exact Ht]. }
  unfold Qd. rewrite (tr_same _ _ _ _ Same), (dm_same _ _ _ _ Same). unfold tr, dm.
  rewrite !rsum_app.
  rewrite (rsum_ext (fun j => en (nw z j)) (fun j => en (nw u' j)) n')
    by (intros; unfold z; rewrite nw_app_l by assumption; reflexivity).
  rewrite (rsum_ext (fun j => ip (nw z j) (nw z j)) (fun j => ip (nw u' j) (nw u' j)) n')
    by (intros; unfold z; rewrite nw_app_l by assumption; reflexivity).
  assert (R1 : rsum (fun j => en (nw z (n' + j))) n <= rho * rsum (fun j => ip (nw z (n' + j)%nat) (nw z (n' + j)%nat)) n).
  { rewrite <- rsum_scal. apply rsum_le. intros j Hj. apply Disc.
    - apply Same, nw_in. lia.
    - intros s Hs. apply nw_orth. apply span_mono with n'; [lia|].
      assert (Q := span_app_l u' n' u 0 s Hs). rewrite Nat.add_0_r in Q. exact Q. }
  lra.
Qed.

(* adding a direction *)
Lemma add_dir : forall u n (w : H), (ip w w = 1 \/ w = zero) -> (forall s, span u n s -> ip s w = 0) ->
  tr (app u n (fun _ => w)) (n + 1) = tr u n + en w /\
  dm (app u n (fun _ => w)) (n + 1) = dm u n + ip w w.
Proof.
  intros u n w N O. set (z := app u n (fun _ => w)).
  assert (Zn : z n = w) by (unfold z; rewrite <- (Nat.add_0_r n) at 2; apply app_r).
  assert (E : nw z n = w).
  { transitivity (z n); [|exact Zn]. apply nw_new; [rewrite Zn; exact N|]. intros s Hs. rewrite Zn. apply O.
    destruct Hs as [c ->]. exists c. apply lincomb_ext_g. intros; apply app_l; assumption. }
  rewrite Nat.add_1_r. unfold tr, dm. simpl. rewrite E.
  rewrite (rsum_ext (fun j => en (nw z j)) (fun j => en (nw u j)) n)
    by (intros; unfold z; rewrite nw_app_l by assumption; reflexivity).
  rewrite (rsum_ext (fun j => ip (nw z j) (nw z j)) (fun j => ip (nw u j) (nw u j)) n)
    by (intros; unfold z; rewrite nw_app_l by assumption; reflexivity).
  split; reflexivity.
Qed.

(* the dimension is at least 1 if the space contains a unit vector *)
Lemma dm_ge_1 : forall u n x, span u n x -> ip x x = 1 -> 1 <= dm u n.
Proof.
  intros u n x Hx N. rewrite <- N, <- (rr_in u n x Hx), rr_sum. unfold dm. apply rsum_le. intros j Hj.
  assert (Q := ip_pos _ (sub (nw u j) (smul (ip (nw u j) x) x))). revert Q. ips.
  rewrite (ip_sym _ x (nw u j)), N. lra.
Qed.

Lemma dm_le : forall u n, dm u n <= INR n.
Proof.
  intros. unfold dm. rewrite <- (Rmult_1_r (INR n)), <- rsum_const. apply rsum_le. intros; apply nw_le_1.
Qed.
End Frames.

Lemma dm_orthonormal : forall (H : IPS) (x : nat -> H) n, orthonormal x n -> dm x n = INR n.
Proof.
  intros H x n O. unfold dm. rewrite <- (Rmult_1_r (INR n)), <- rsum_const. apply rsum_ext.
  intros j Hj. assert (N : ip (x j) (x j) = 1) by (rewrite (O j j Hj Hj), Nat.eqb_refl; reflexivity).
  rewrite nw_new; [exact N|left; exact N|]. intros s Hs.
  apply (span_orth x j _ _ Hs). intros i Hi. rewrite (O i j) by lia.
  destruct (Nat.eqb_spec i j); [lia|reflexivity].
Qed.

(* ------------------------------------------------------------------ *)
(* Algorithm 1 with arbitrary spaces S_t that keep y_t, the residual    *)
(* K xh_{t+1} - b and the new direction. Index t is t+1 in the paper.   *)
(* ------------------------------------------------------------------ *)

(* S + span w *)
Definition Splus {H : IPS} (S : H -> Prop) (w : H) (u : H) : Prop :=
  exists s c, S s /\ u = add s (smul c w).

Definition fin_dim {H : IPS} (S : H -> Prop) (u : nat -> H) (n : nat) : Prop :=
  forall x, S x <-> span u n x.

Section Core.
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

Definition resid (t : nat) : H := sub (K (xh t)) b.

(* y_t maximizes D over S_t, exact line search for xh_{t+1} *)
Definition dual_step (t : nat) : Prop :=
  Sp t (y t) /\ forall u, Sp t u -> D r Ks b xm u <= D r Ks b xm (y t).
Definition primal_step (t : nat) : Prop :=
  exists s, 0 <= s <= 1 /\ xh (S t) = segment (xh t) (xm (y t)) s /\
    forall s', 0 <= s' <= 1 -> F r K b (xh (S t)) <= F r K b (segment (xh t) (xm (y t)) s').
(* second and third fact of (facts) *)
Definition keeps (t : nat) : Prop :=
  Sp (S t) (y t) /\ Sp (S t) (gradD K b xm (y t)) /\ Sp (S t) (resid (S t)).

Hypothesis Start : C (xh 0%nat).
Hypothesis Res0 : Sp 0%nat (resid 0).
Hypothesis Fin : forall t, exists u n, fin_dim (Sp t) u n.
Hypothesis Dual : forall t, dual_step t.
Hypothesis Primal : forall t, primal_step t.
Hypothesis Keep : forall t, keeps t.

Let gr := gfD K b xm.
Let fd := fD r Ks b xm.
Let low : lower_bound fd gr := fD_lower C r K Ks b xm Kadj Hxm.

Lemma Sp_add : forall t u w, Sp t u -> Sp t w -> Sp t (add u w).
Proof.
  intros t u w Hu Hw. destruct (Fin t) as [f [n E]]. apply E. apply span_add; apply E; assumption.
Qed.
Lemma Sp_smul : forall t c u, Sp t u -> Sp t (smul c u).
Proof. intros t c u Hu. destruct (Fin t) as [f [n E]]. apply E, span_smul, E, Hu. Qed.

(* first fact of (facts) *)
Lemma orth_Sp : forall t u, Sp t u -> ip (gr (y t)) u = 0.
Proof.
  intros t u Hu. destruct (Dual t) as [D1 D2].
  apply (line_min fd gr B Blin upp). intro s. unfold fd, fD. apply Ropp_le_contravar, D2.
  apply Sp_add; [exact D1|]. apply Sp_smul, Hu.
Qed.

Lemma orth_next : forall t, ip (gr (y (S t))) (gr (y t)) = 0.
Proof. intro t. unfold gr, gfD at 2. apply orth_Sp, Sp_smul. apply (Keep t). Qed.

Lemma res_Sp : forall t, Sp t (resid t).
Proof. intros [|t]; [exact Res0|apply (Keep t)]. Qed.

Lemma xh_C : forall t, C (xh t).
Proof.
  induction t; [exact Start|]. destruct (Primal t) as [s [Hs [-> _]]].
  apply (Sc0 _ _ s IHt (proj1 (Hxm (y t))) Hs).
Qed.

Let gp := gap r K Ks b xm xh y.
Let Gq := G gr y.

(* Lemma step (a) *)
Lemma lm_step : forall t th, 0 <= th <= 1 ->
  gp (S t) <= (1 - th) * gp t + / 2 * (th * th) * Gq t - (fd (y t) - fd (y (S t))).
Proof.
  intros t th Hth. unfold gp, gap. destruct (Primal t) as [s [_ [_ M]]].
  specialize (M th Hth). set (x := segment (xh t) (xm (y t)) th) in *.
  assert (Cx := xh_C t). destruct (Hxm (y t)) as [Cp _].
  destruct (Sc0 _ _ th Cx Cp Hth) as [_ S1]. fold (segment (xh t) (xm (y t)) th) in S1. fold x in S1.
  assert (Q := gap_formula r K Ks b xm Kadj x (y t)). assert (Q0 := gap_formula r K Ks b xm Kadj (xh t) (y t)).
  set (a := sub (sub (K (xh t)) b) (y t)) in *.
  assert (E : sub (sub (K x) b) (y t) = add (smul (1 - th) a) (smul (- th) (gr (y t)))).
  { unfold x, segment, a, gr, gfD, gradD. rewrite (proj1 Klin), !(proj2 Klin). apply vext. ips. ring. }
  assert (O : ip (gr (y t)) a = 0).
  { apply orth_Sp. unfold a. unfold sub at 1. apply Sp_add; [apply res_Sp|]. apply Sp_smul, (Dual t). }
  assert (E2 : ip (sub (sub (K x) b) (y t)) (sub (sub (K x) b) (y t)) =
     (1 - th) * (1 - th) * ip a a + th * th * Gq t).
  { rewrite E. unfold Gq, G, g. ips. rewrite (ip_sym _ a (gr (y t))), O. ring. }
  rewrite E2 in Q.
  assert (E3 : ip (Ks (y t)) x = (1 - th) * ip (Ks (y t)) (xh t) + th * ip (Ks (y t)) (xm (y t))).
  { unfold x, segment. ips. ring. }
  rewrite E3 in Q. assert (N := ip_pos _ a). unfold fd, fD.
  assert (N2 : (1 - th) * (1 - th) * ip a a <= (1 - th) * ip a a).
  { apply Rmult_le_compat_r; [exact N|]. clear - Hth. nra. }
  assert (F r K b (xh t) = D r Ks b xm (y t) + / 2 * ip a a
     + (r (xh t) + ip (Ks (y t)) (xh t) - (r (xm (y t)) + ip (Ks (y t)) (xm (y t))))) as -> by lra.
  lra.
Qed.

Lemma lm_pos : forall t, 0 <= gp t.
Proof. intro t. assert (Q := weak_duality C r K Ks b xm Kadj Hxm (xh t) (y t) (xh_C t)). unfold gp, gap. lra. Qed.

Lemma fd_mono : forall t, fd (y (S t)) <= fd (y t).
Proof. intro t. unfold fd, fD. apply Ropp_le_contravar. apply (proj2 (Dual (S t))), (Keep t). Qed.

Lemma lm_mono : forall t n, gp (n + t) <= gp t.
Proof.
  intros t n; induction n; [simpl; lra|]. simpl plus.
  assert (Q := lm_step (n + t) 0 ltac:(lra)). assert (M := fd_mono (n+t)). lra.
Qed.

Variables (e : nat -> H) (k : nat) (P : R).
Hypothesis HP : 1 <= P.
Hypothesis He : orthonormal e k.
Hypothesis Hout : forall u, (forall i, (i < k)%nat -> ip (e i) u = 0) ->
  ip u (B u) <= (P - 1) * ip u u.

Let aa := a gr e k y.
Let vv := vs gr e k y.

(* (twograd); only two consecutive gradients are orthogonal here *)
Lemma lm_twograd : forall t, vv t * (Gq t + Gq (S t)) <= 2 * P * (fd (y t) - fd (y (S t))).
Proof.
  intro t.
  assert (E : ip (gr (y (S t))) (sub (y t) (y (S t))) = 0).
  { apply orth_Sp. unfold sub. apply Sp_add; [apply (Keep t)|apply Sp_smul, (Dual (S t))]. }
  assert (Q := pair_gain fd gr B Blin low upp e k P HP He Hout _ _ E).
  fold (g gr y t) (g gr y (S t)) in Q.
  assert (O := orth_next t). fold (g gr y t) (g gr y (S t)) in O.
  replace (ip (sub (g gr y t) (g gr y (S t))) (sub (g gr y t) (g gr y (S t)))) with (Gq t + Gq (S t)) in Q
    by (ips; rewrite (ip_sym _ (g gr y t) (g gr y (S t))), O; unfold Gq, G; ring).
  assert (Q2 : rsum (fun i => ip (e i) (sub (g gr y t) (g gr y (S t))) * ip (e i) (sub (g gr y t) (g gr y (S t)))) k
     <= (Gq t + Gq (S t)) * (aa t + aa (S t))).
  { unfold aa, a. rewrite <- rsum_add, <- rsum_scal. apply rsum_le. intros i _. ips.
    rewrite !(g_v gr y). assert (Q1 := sqrt_sqrt (Gq t) (G_pos gr y t)).
    assert (Q3 := sqrt_sqrt (Gq (S t)) (G_pos gr y (S t))). fold Gq.
    set (p := sqrt (Gq t)) in *. set (q := sqrt (Gq (S t))) in *.
    rewrite <- Q1, <- Q3. set (m := ip (e i) (v gr y t)). set (n := ip (e i) (v gr y (S t))).
    assert (Z := Rle_0_sqr (p * n + q * m)). unfold Rsqr in Z. lra. }
  assert (M := fd_mono t).
  assert (P1 := G_pos gr y t). assert (P2 := G_pos gr y (S t)). fold Gq in P1, P2.
  unfold vv, vs. fold aa. destruct (Rle_dec 0 (1 - aa t - aa (S t))) as [L|L].
  - rewrite Rmax_right by lra. lra.
  - rewrite Rmax_left by lra. rewrite Rmult_0_l. apply Rmult_le_pos; lra.
Qed.

(* the rate for any lower bound sg of the sum of the varsigma_t *)
Theorem lm_rate : forall N sg, sg <= rsum vv N -> gp N <= gp 0%nat * exp (- (sg - / 2) / Theta P).
Proof.
  intros N sg Hs. destruct (Theta_eq P HP) as [_ T1].
  assert (R := recursion P vv gp Gq (fun t => fd (y t)) HP (vs_range gr e k y) (G_pos gr y) lm_pos lm_twograd
     (fun t => lm_step t _ (theta_range P vv HP (vs_range gr e k y) t)) N).
  apply Rle_trans with (1 := R). apply Rmult_le_compat_l; [apply lm_pos|].
  assert (LE : - (rsum vv N - / 2) / Theta P <= - (sg - / 2) / Theta P).
  { apply Rmult_le_compat_r; [apply Rlt_le, Rinv_0_lt_compat; lra|lra]. }
  destruct (Rle_lt_or_eq_dec _ _ LE) as [LT|EQ]; [apply Rlt_le, exp_increasing; exact LT|rewrite EQ; lra].
Qed.

Lemma lm_zero : forall t N, (t < N)%nat -> Gq t = 0 -> gp N <= 0.
Proof.
  intros t N L Z. assert (Q := lm_step t 1 ltac:(lra)). rewrite Z in Q. assert (M := fd_mono t).
  assert (M2 := lm_mono (S t) (N - S t)). replace (N - S t + S t)%nat with N in M2 by lia. lra.
Qed.

(* ------------------------------------------------------------------ *)
(* Bookkeeping of the trace T(S) = tr (P_S E) and of the dimension      *)
(* ------------------------------------------------------------------ *)
Variable rho : R.
Hypothesis Hrho : 0 <= rho.
Hypothesis Inside : forall t u, Sp (S t) u -> Splus (Sp t) (gradD K b xm (y t)) u.
(* a direction discarded at a reset has a small outlier component *)
Hypothesis Discard : forall t x, Splus (Sp t) (gradD K b xm (y t)) x ->
  (forall s, Sp (S t) s -> ip s x = 0) -> en e k x <= rho * ip x x.

Lemma vv_norm : forall t, ip (v gr y t) (v gr y t) = 1 \/ v gr y t = zero.
Proof.
  intro t. destruct (Req_dec (Gq t) 0) as [E|E].
  - right. unfold v. assert (Z := ip_def _ _ E). rewrite Z. apply vext. ips. ring.
  - left. unfold v. ips. fold (G gr y t). fold Gq. assert (Q := sqrt_sqrt (Gq t) (G_pos gr y t)).
    assert (sqrt (Gq t) <> 0) by (intro Z; rewrite Z in Q; lra).
    rewrite <- Q at 3. field. assumption.
Qed.

Lemma v_orth_Sp : forall t s, Sp t s -> ip s (v gr y t) = 0.
Proof.
  intros t s Hs. unfold v, g. rewrite ip_smul_r, ip_sym, orth_Sp by exact Hs. ring.
Qed.

Lemma grad_as_v : forall t, gradD K b xm (y t) = smul (- sqrt (Gq t)) (v gr y t).
Proof.
  intro t. assert (E : g gr y t = smul (sqrt (Gq t)) (v gr y t)).
  { apply vext. set (d := sub _ _). unfold d at 2, sub. rewrite ip_add_r, ip_smul_r, (g_v gr y t d), ip_smul_r. fold Gq. ring. }
  replace (gradD K b xm (y t)) with (smul (-1) (g gr y t)) by (unfold g, gr, gfD; apply vext; ips; ring).
  rewrite E. apply vext. ips. ring.
Qed.

Lemma v_in : forall t, Sp (S t) (v gr y t).
Proof. intro t. unfold v, g, gr, gfD. apply Sp_smul, Sp_smul, (Keep t). Qed.

(* S_t + span v_{t+1} as a span *)
Lemma Splus_span : forall t u n, fin_dim (Sp t) u n ->
  fin_dim (Splus (Sp t) (gradD K b xm (y t))) (app u n (fun _ => v gr y t)) (n + 1).
Proof.
  intros t u n E x. split.
  - intros [s [c [Hs ->]]]. rewrite grad_as_v. apply span_add; [apply span_app_l, E, Hs|].
    apply span_smul, span_smul. apply span_app_r. exact (span_last (fun _ : nat => v gr y t) 0).
  - intro Hx. destruct (span_app_inv _ _ _ _ _ Hx) as [s [z [Hs [[c Hz] ->]]]].
    simpl in Hz. exists s. exists (- (c 0%nat * / sqrt (Gq t))). split; [apply E, Hs|].
    rewrite Hz. unfold v. change (G gr y t) with (Gq t). set (sq := / sqrt (Gq t)).
    unfold g, gr, gfD. apply vext. ips. ring.
Qed.

Lemma chain_Q : forall n u0 n0 u m, fin_dim (Sp 0) u0 n0 -> fin_dim (Sp n) u m ->
  rsum aa n <= Qd e k rho u m - Qd e k rho u0 n0 + rho * INR n.
Proof.
  induction n; intros u0 n0 u m E0 E.
  - assert (Same : same_span u0 n0 u m) by (intro x; rewrite <- (E0 x), <- (E x); reflexivity).
    unfold Qd. rewrite (tr_same e k _ _ _ _ Same), (dm_same _ _ _ _ Same). simpl. lra.
  - destruct (Fin n) as [u' [m' E']]. assert (I := IHn u0 n0 u' m' E0 E').
    assert (Eb := Splus_span n u' m' E').
    destruct (add_dir e k u' m' (v gr y n) (vv_norm n) (fun s Hs => v_orth_Sp n s (proj2 (E' s) Hs))) as [T1 T2].
    assert (Q : Qd e k rho (app u' m' (fun _ => v gr y n)) (m' + 1) <= Qd e k rho u m).
    { apply Qd_sub.
      - intros x Hx. apply Eb, Inside, E, Hx.
      - intros x Hx Ho. apply (Discard n); [apply Eb, Hx|]. intros s Hs. apply Ho, E, Hs. }
    unfold Qd at 1 in Q. rewrite T1, T2 in Q. unfold Qd at 1 in I.
    assert (N1 : rho * ip (v gr y n) (v gr y n) <= rho).
    { rewrite <- (Rmult_1_r rho) at 2. apply Rmult_le_compat_l; [exact Hrho|apply v_norm]. }
    rewrite S_INR. simpl rsum. change (aa n) with (en e k (v gr y n)). lra.
Qed.

(* sum of a_{t+1} over t <= n+1 *)
Lemma sum_a : forall n u0 n0 u m, fin_dim (Sp 0) u0 n0 -> fin_dim (Sp n) u m ->
  rsum aa (S n) <= INR k - tr e k u0 n0 + rho * (INR n + dm u0 n0 - dm u m).
Proof.
  intros n u0 n0 u m E0 E. assert (Q := chain_Q n u0 n0 u m E0 E).
  destruct (add_dir e k u m (v gr y n) (vv_norm n) (fun s Hs => v_orth_Sp n s (proj2 (E s) Hs))) as [T1 _].
  assert (T := tr_le e k (app u m (fun _ => v gr y n)) (m+1) He). rewrite T1 in T.
  unfold Qd in Q. simpl rsum. change (aa n) with (en e k (v gr y n)). lra.
Qed.

Lemma vv_sum : forall N, INR N - rsum aa N - rsum aa (S N) <= rsum vv N.
Proof.
  intro N. apply Rle_trans with (rsum (fun t => 1 + ((-1) * aa t + (-1) * aa (S t))) N).
  - rewrite !rsum_add, !rsum_scal, rsum_const, rsum_shift. assert (A0 := a_pos gr e k y 0). fold aa in A0. lra.
  - apply rsum_le. intros t _. unfold vv, vs. fold aa. eapply Rle_trans; [|apply Rmax_r]. lra.
Qed.

Lemma sum_a_pos : (forall u, Sp 0%nat u <-> span (fun _ => resid 0) 1 u) ->
  forall N, (forall t, (t < N)%nat -> Gq t <> 0) ->
  forall n, (n <= N)%nat -> rsum aa (S n) <= INR k + rho * INR n.
Proof.
  intros S0 N Pos n Hn. set (u0 := fun _ : nat => resid 0).
  assert (T0 := tr_pos e k u0 1). assert (D0 := dm_le u0 1). simpl (INR 1) in D0.
  destruct (Fin n) as [u [m E]]. assert (Q := sum_a n u0 1 u m S0 E).
  assert (Dn : dm u0 1 <= dm u m).
  { destruct n.
    - right. apply dm_same. intro x. split; intro Hx.
      + apply (proj1 (E x)), (proj2 (S0 x)), Hx.
      + apply (proj1 (S0 x)), (proj2 (E x)), Hx.
    - apply Rle_trans with (1 := D0). apply (dm_ge_1 u m (v gr y n)); [apply E, v_in|].
      destruct (vv_norm n) as [V|V]; [exact V|exfalso]. apply (Pos n); [lia|].
      unfold Gq, G. rewrite (g_v gr y n), V, ip_zero_r. ring. }
  assert (rho * (INR n + dm u0 1 - dm u m) <= rho * INR n) by (apply Rmult_le_compat_l; lra).
  lra.
Qed.

(* (memrate) for a one-dimensional start space *)
Theorem memory_core : (forall u, Sp 0%nat u <-> span (fun _ => resid 0) 1 u) ->
  forall N, gp N <= gp 0%nat * exp (- ((1 - 2 * rho) * INR N - 2 * INR k - / 2) / Theta P).
Proof.
  intros S0 N. set (u0 := fun _ : nat => resid 0).
  assert (T0 := tr_pos e k u0 1). assert (D0 := dm_le u0 1). simpl (INR 1) in D0.
  assert (K0 := pos_INR k). assert (N0 := pos_INR N).
  assert (Dec : (forall t, (t < N)%nat -> Gq t <> 0) \/ exists t, (t < N)%nat /\ Gq t = 0).
  { clear. induction N; [left; intros; lia|]. destruct IHN as [A|[t [T1 T2]]].
    - destruct (Req_dec (Gq N) 0) as [E|E]; [right; exists N; split; [lia|exact E]|].
      left. intros t Ht. destruct (Nat.eq_dec t N) as [->|D]; [exact E|apply A; lia].
    - right. exists t. split; [lia|exact T2]. }
  destruct Dec as [Pos|[t [Ht Zt]]].
  - assert (Sa := sum_a_pos S0 N Pos).
    apply lm_rate. apply Rle_trans with (2 := vv_sum N).
    assert (A2 := Sa N (le_n N)). destruct N as [|M].
    + simpl in A2 |- *. lra.
    + assert (A1 := Sa M ltac:(lia)). rewrite S_INR in *.
      assert (0 <= rho) by exact Hrho. lra.
  - apply Rle_trans with (1 := lm_zero t N Ht Zt). apply Rmult_le_pos; [apply lm_pos|apply Rlt_le, exp_pos].
Qed.

(* The bound without the first gap for limited memory: the first step with few
   outlier components, then the recursion *)
Theorem memory_free : (forall u, Sp 0%nat u <-> span (fun _ => resid 0) 1 u) -> 2 * rho < 1 ->
  forall ystar, (forall u, fd ystar <= fd u) ->
  forall N, 2 * INR k + 5 / 2 <= (1 - 2 * rho) * INR N ->
  gp N <= 2 * (INR k + 1) / (1 - 2 * rho) * P * (fd (y 0%nat) - fd ystar)
          * exp (- ((1 - 2 * rho) * INR N - 2 * INR k - 5 / 2) / Theta P).
Proof.
  intros S0 Hr1 ystar Hmin N HN.
  assert (K0 := pos_INR k). set (w := 1 - 2 * rho) in *. assert (W0 : 0 < w) by (unfold w; lra).
  set (s := 2 * (INR k + 1) / w).
  assert (Sw : s * w = 2 * (INR k + 1)) by (unfold s; field; lra).
  assert (Sp1 : 0 < s) by (unfold s; apply Rmult_lt_0_compat; [lra|apply Rinv_0_lt_compat; lra]).
  assert (Si : s * / s = 1) by (apply Rinv_r; lra).
  assert (I0 : 0 < / s) by (apply Rinv_0_lt_compat; lra).
  assert (Iw : / s * (2 * (INR k + 1)) = w) by (rewrite <- Sw, <- Rmult_assoc, Rinv_l by lra; ring).
  assert (Df0 : 0 <= fd (y 0%nat) - fd ystar) by (specialize (Hmin (y 0%nat)); lra).
  assert (Dec : (forall t, (t < N)%nat -> Gq t <> 0) \/ exists t, (t < N)%nat /\ Gq t = 0).
  { clear. induction N; [left; intros; lia|]. destruct IHN as [A|[t [T1 T2]]].
    - destruct (Req_dec (Gq N) 0) as [E|E]; [right; exists N; split; [lia|exact E]|].
      left. intros t Ht. destruct (Nat.eq_dec t N) as [->|D]; [exact E|apply A; lia].
    - right. exists t. split; [lia|exact T2]. }
  destruct Dec as [Pos|[t [Ht Zt]]].
  2:{ apply Rle_trans with (1 := lm_zero t N Ht Zt). fold s.
      apply Rmult_le_pos; [apply Rmult_le_pos; [apply Rmult_le_pos; lra|exact Df0]|apply Rlt_le, exp_pos]. }
  assert (Sa := sum_a_pos S0 N Pos).
  set (q := fun t => aa t + aa (S t)).
  assert (Q0 : forall t, 0 <= q t).
  { intro t. unfold q. assert (A1 := a_pos gr e k y t). assert (A2 := a_pos gr e k y (S t)). fold aa in A1, A2. lra. }
  assert (Qs : forall n, (n <= N)%nat -> rsum q n <= 2 * INR k + 2 * rho * INR n).
  { intros n Hn. unfold q. rewrite rsum_add, rsum_shift. assert (A0 := a_pos gr e k y 0). fold aa in A0.
    assert (A2 := Sa n Hn). destruct n as [|m].
    - simpl in A2 |- *. lra.
    - assert (A1 := Sa m ltac:(lia)). rewrite S_INR in *. lra. }
  assert (Low : forall n, (forall j, (j < n)%nat -> 1 - / s <= q j) -> INR n * (1 - / s) <= rsum q n).
  { intros n Hn. rewrite <- rsum_const. apply rsum_le. exact Hn. }
  (* n steps with many outlier components need n / s < 1 *)
  assert (Few : forall n, (n <= N)%nat -> (forall j, (j < n)%nat -> 1 - / s <= q j) -> INR n * / s < 1).
  { intros n Hn Hq. assert (L := Low n Hq). assert (U := Qs n Hn).
    set (z := INR n * / s). assert (Z : INR n * w = z * (2 * (INR k + 1))) by (unfold z; rewrite <- Iw; ring).
    assert (INR n * w <= 2 * INR k + z) by (unfold z, w; lra).
    destruct (Rlt_le_dec z 1) as [L1|L1]; [exact L1|exfalso]. nra. }
  destruct (first_index q (1 - / s) N) as [[t0 [T1 [T2 T3]]]|Bad].
  2:{ exfalso. assert (F := Few N (le_n N) Bad).
      assert (INR N * w = INR N * / s * (2 * (INR k + 1))) by (rewrite <- Iw; ring). nra. }
  assert (Tz := Few t0 ltac:(lia) T3).
  assert (Mo0 : fd (y t0) <= fd (y 0%nat)).
  { clear - Start Res0 Fin Dual Primal Keep Klin Kadj Hxm Sc0 Blin upp. induction t0 as [|t IH]; [lra|].
    assert (M := fd_mono t). lra. }
  set (Df := fd (y 0%nat) - fd ystar) in *.
  assert (Start1 : gp (S t0) <= s * P * Df).
  { assert (T := lm_twograd t0). assert (St := lm_step t0 1 ltac:(lra)). assert (Mt := fd_mono t0).
    assert (V : / s <= vv t0) by (unfold vv, vs; fold aa; eapply Rle_trans; [|apply Rmax_r]; unfold q in T2; lra).
    assert (G1 := G_pos gr y t0). assert (G2 := G_pos gr y (S t0)). fold Gq in G1, G2.
    assert (W : / s * Gq t0 <= 2 * P * (fd (y t0) - fd (y (S t0)))) by nra.
    assert (W2 : Gq t0 <= s * (2 * P * (fd (y t0) - fd (y (S t0))))).
    { apply Rmult_le_compat_l with (r := s) in W; [|lra]. rewrite <- Rmult_assoc, Si in W. lra. }
    assert (Ms := Hmin (y (S t0))).
    assert (W3 : s * P * (fd (y t0) - fd (y (S t0))) <= s * P * Df) by (apply Rmult_le_compat_l; [nra|unfold Df; lra]).
    lra. }
  destruct (Nat.le_exists_sub (S t0) N ltac:(lia)) as [n [En _]].
  set (c := S t0) in *.
  assert (R := recursion P (fun i => vv (c + i)%nat) (fun i => gp (c + i)%nat) (fun i => Gq (c + i)%nat)
     (fun i => fd (y (c + i)%nat)) HP (fun i => vs_range gr e k y (c + i)%nat) (fun i => G_pos gr y (c + i)%nat)
     (fun i => lm_pos (c + i)%nat)).
  cbv beta in R. rewrite !Nat.add_0_r in R.
  assert (R1 := R (fun i => eq_ind_r (fun m => vv (c + i)%nat * (Gq (c + i)%nat + Gq m) <=
       2 * P * (fd (y (c + i)%nat) - fd (y m))) (lm_twograd (c + i)%nat) (Nat.add_succ_r c i))).
  assert (R2 := R1 (fun i => eq_ind_r (fun m => gp m <= (1 - theta P (fun j => vv (c + j)%nat) i) * gp (c + i)%nat
       + / 2 * (theta P (fun j => vv (c + j)%nat) i * theta P (fun j => vv (c + j)%nat) i) * Gq (c + i)%nat
       - (fd (y (c + i)%nat) - fd (y m)))
       (lm_step (c + i)%nat _ (theta_range P (fun j => vv (c + j)%nat) HP (fun j => vs_range gr e k y (c + j)%nat) i))
       (Nat.add_succ_r c i)) n).
  replace (c + n)%nat with N in R2 by lia.
  assert (Sum : w * INR N - 2 * INR k - 2 <= rsum (fun i => vv (c + i)%nat) n).
  { assert (B1 : rsum (fun i => 1 + (-1) * q (c + i)%nat) n <= rsum (fun i => vv (c + i)%nat) n).
    { apply rsum_le. intros i _. unfold vv, vs, q. fold aa. eapply Rle_trans; [|apply Rmax_r]. lra. }
    rewrite rsum_add, rsum_scal, rsum_const in B1.
    assert (B2 := Qs (c + n)%nat ltac:(lia)). rewrite rsum_split in B2.
    assert (B3 : INR t0 * (1 - / s) <= rsum q c).
    { unfold c. simpl. assert (L := Low t0 T3). assert (Q1 := Q0 t0). lra. }
    assert (B4 : INR N = INR t0 + 1 + INR n) by (rewrite En, plus_INR; unfold c; rewrite S_INR; ring).
    replace (c + n)%nat with N in B2 by lia. unfold w. lra. }
  apply Rle_trans with (1 := R2). fold s.
  destruct (Theta_eq P HP) as [_ Th1].
  assert (LE : - (rsum (fun i => vv (c + i)%nat) n - / 2) / Theta P <= - (w * INR N - 2 * INR k - 5 / 2) / Theta P).
  { apply Rmult_le_compat_r; [apply Rlt_le, Rinv_0_lt_compat; lra|lra]. }
  assert (LX : exp (- (rsum (fun i => vv (c + i)%nat) n - / 2) / Theta P) <= exp (- (w * INR N - 2 * INR k - 5 / 2) / Theta P)).
  { destruct (Rle_lt_or_eq_dec _ _ LE) as [LT|EQ]; [apply Rlt_le, exp_increasing; exact LT|rewrite EQ; lra]. }
  apply Rmult_le_compat; [apply lm_pos|apply Rlt_le, exp_pos|exact Start1|exact LX].
Qed.

End Core.

(* ------------------------------------------------------------------ *)
(* Eigenvalues of M and leading Ritz vectors                            *)
(* ------------------------------------------------------------------ *)

(* e_0..e_{q-1} are orthonormal eigenvectors of M for the q largest
   eigenvalues lam 0 >= lam 1 >= ..., and lam q is the next one in the
   max-min sense. In a space of dimension < q the family is filled up with
   zero vectors and eigenvalues 0. For M = K K^T, lam i is sigma_{i+1}^2. *)
Definition leading_eigen {H : IPS} (M : H -> H) (e : nat -> H) (lam : nat -> R) (q : nat) : Prop :=
  (forall i j, (i < q)%nat -> (j < q)%nat -> i <> j -> ip (e i) (e j) = 0) /\
  (forall i, (i < q)%nat -> ip (e i) (e i) = 1 \/ (e i = zero /\ lam i = 0)) /\
  (forall i, (i < q)%nat -> M (e i) = smul (lam i) (e i)) /\
  (forall i j, (i <= j)%nat -> (j <= q)%nat -> lam j <= lam i) /\
  0 <= lam q /\
  (forall u, (forall i, (i < q)%nat -> ip (e i) u = 0) -> ip u (M u) <= lam q * ip u u).

(* x_0..x_{m-1} are m = min(q, dim U) leading Ritz vectors of M on U: x_0..x_{d-1}
   is an orthonormal basis of U, M x_i - th_i x_i is orthogonal to U, and
   the Ritz values th_i are ordered. Equal Ritz values may be ordered
   arbitrarily. *)
Definition leading_ritz {H : IPS} (M : H -> H) (U : H -> Prop) (q : nat) (x : nat -> H) (m : nat) : Prop :=
  exists (d : nat) (th : nat -> R),
    m = Nat.min q d /\ orthonormal x d /\ fin_dim U x d /\
    (forall i w, (i < d)%nat -> U w -> ip w (sub (M (x i)) (smul (th i) (x i))) = 0) /\
    (forall i j, (i <= j)%nat -> (j < d)%nat -> th j <= th i).

Section Ritz.
Context {H : IPS}.
Variable M : H -> H.
Hypothesis Ml : linear M.

Lemma M_lincomb : forall c (x : nat -> H) n w, ip (M (lincomb c x n)) w = rsum (fun i => c i * ip (M (x i)) w) n.
Proof.
  destruct Ml as [M1 M2]. intros c x n w; induction n; simpl.
  - assert (Z : @zero H = smul 0 zero) by (apply vext; ips; ring). rewrite Z, M2, ip_smul. ring.
  - rewrite M1, M2. ips. rewrite IHn. ring.
Qed.

(* the quadratic form in a Ritz basis *)
Lemma ritz_form : forall (x : nat -> H) th d, orthonormal x d ->
  (forall i w, (i < d)%nat -> span x d w -> ip w (sub (M (x i)) (smul (th i) (x i))) = 0) ->
  forall c n, (n <= d)%nat ->
  ip (lincomb c x n) (M (lincomb c x n)) = rsum (fun i => th i * (c i * c i)) n /\
  ip (lincomb c x n) (lincomb c x n) = rsum (fun i => c i * c i) n.
Proof.
  intros x th d O Rz c n Hn. set (w := lincomb c x n).
  assert (Ow : orthonormal x n) by (intros i j Hi Hj; apply O; lia).
  assert (Sw : span x d w) by (apply span_mono with n; [exact Hn|]; exists c; reflexivity).
  assert (Xw : forall i, (i < n)%nat -> ip (x i) w = c i) by (intros; apply ip_e_lincomb; assumption).
  split.
  - rewrite ip_sym. unfold w at 1. rewrite M_lincomb. apply rsum_ext. intros i Hi.
    assert (Q := Rz i w ltac:(lia) Sw). unfold sub in Q. rewrite ip_add_r, !ip_smul_r in Q.
    rewrite (ip_sym _ w (x i)), (Xw i Hi) in Q. rewrite (ip_sym _ (M (x i)) w).
    replace (ip w (M (x i))) with (th i * c i) by lra. ring.
  - unfold w at 1. rewrite ip_lincomb. apply rsum_ext. intros i Hi. rewrite (Xw i Hi). ring.
Qed.

(* in a space of dimension q+1 there is a unit vector orthogonal to q given
   vectors *)
Lemma orth_vector : forall (x e : nat -> H) q, orthonormal x (S q) ->
  exists z, span x (S q) z /\ ip z z = 1 /\ forall i, (i < q)%nat -> ip (e i) z = 0.
Proof.
  intros x e q O. set (pe := fun i => pr x (S q) (e i)). set (f := app pe q x).
  assert (Same : same_span x (S q) f (q + S q)).
  { intro z. split; [apply span_app_r|]. intro Hz.
    destruct (span_app_inv _ _ _ _ _ Hz) as [s [t [Hs [Ht ->]]]]. apply span_add; [|exact Ht].
    apply (span_incl pe q); [|exact Hs]. intros. apply pr_span. }
  assert (D := dm_same _ _ _ _ Same). rewrite (dm_orthonormal _ _ _ O) in D. unfold dm in D.
  rewrite rsum_app in D. assert (D1 := dm_le f q). unfold dm in D1. rewrite S_INR in D.
  (* one of the last q+1 vectors is not zero *)
  assert (Ex : forall n, (exists j, (j < n)%nat /\ ip (nw f (q + j)%nat) (nw f (q + j)%nat) = 1) \/
     rsum (fun j => ip (nw f (q + j)%nat) (nw f (q + j)%nat)) n = 0).
  { induction n; [right; reflexivity|]. destruct IHn as [[j [Hj E]]|E]; [left; exists j; split; [lia|exact E]|].
    destruct (nw_norm f (q + n)) as [N|N]; [left; exists n; split; [lia|exact N]|].
    right. simpl. rewrite E, N, ip_zero_l. ring. }
  destruct (Ex (S q)) as [[j [Hj E]]|E]; [|lra].
  assert (Sz : span x (S q) (nw f (q + j)%nat)) by (apply Same, nw_in; lia).
  exists (nw f (q + j)%nat). split; [exact Sz|]. split; [exact E|]. intros i Hi.
  assert (O1 : ip (pe i) (nw f (q + j)%nat) = 0).
  { apply nw_orth. rewrite <- (app_l pe q x i Hi). apply (span_gen f). lia. }
  assert (O2 := span_pr_orth x (S q) (e i) _ Sz). fold (pe i) in O2.
  unfold sub in O2. rewrite ip_add_r, ip_smul_r in O2.
  rewrite (ip_sym _ _ (pe i)), O1 in O2. rewrite ip_sym. lra.
Qed.

(* Cauchy interlacing: the (q+1)st Ritz value is at most lam q, for every
   bound lam q of the form on the complement of q vectors *)
Lemma interlacing : forall (x : nat -> H) th d (e : nat -> H) q s, orthonormal x d -> (q < d)%nat ->
  (forall i w, (i < d)%nat -> span x d w -> ip w (sub (M (x i)) (smul (th i) (x i))) = 0) ->
  (forall i j, (i <= j)%nat -> (j < d)%nat -> th j <= th i) ->
  (forall u, (forall i, (i < q)%nat -> ip (e i) u = 0) -> ip u (M u) <= s * ip u u) ->
  th q <= s.
Proof.
  intros x th d e q s O Hq Rz Mono Bd.
  destruct (orth_vector x e q) as [z [[c Hz] [N Oz]]]; [intros i j Hi Hj; apply O; lia|].
  assert (Q := Bd z Oz). destruct (ritz_form x th d O Rz c (S q) ltac:(lia)) as [F1 F2].
  rewrite <- Hz in F1, F2. rewrite F1, N in Q. rewrite N in F2.
  assert (L : rsum (fun i => th q * (c i * c i)) (S q) <= rsum (fun i => th i * (c i * c i)) (S q)).
  { apply rsum_le. intros i Hi. apply Rmult_le_compat_r; [apply Rle_0_sqr|]. apply Mono; lia. }
  rewrite rsum_scal, <- F2 in L. lra.
Qed.

(* the Ritz property that the proof of Theorem mem uses *)
Lemma ritz_property : forall U q x m (e : nat -> H) s, leading_ritz M U q x m ->
  (forall u, (forall i, (i < q)%nat -> ip (e i) u = 0) -> ip u (M u) <= s * ip u u) ->
  forall u, U u -> (forall i, (i < m)%nat -> ip (x i) u = 0) -> ip u (M u) <= s * ip u u.
Proof.
  intros U q x m e s [d [th [-> [O [E [Rz Mono]]]]]] Bd u Hu Ou.
  assert (Rz' : forall i w, (i < d)%nat -> span x d w -> ip w (sub (M (x i)) (smul (th i) (x i))) = 0)
    by (intros i w Hi Hw; apply Rz; [exact Hi|apply E, Hw]).
  destruct (proj1 (E u) Hu) as [c Hc]. destruct (ritz_form x th d O Rz' c d (le_n d)) as [F1 F2].
  rewrite <- Hc in F1, F2. rewrite F1, F2.
  assert (Cx : forall i, (i < d)%nat -> ip (x i) u = c i) by (intros; rewrite Hc; apply ip_e_lincomb; assumption).
  rewrite <- rsum_scal. apply rsum_le. intros i Hi.
  destruct (Nat.lt_ge_cases i (Nat.min q d)) as [L|L].
  - rewrite <- (Cx i Hi), (Ou i L). lra.
  - assert (Hq : (q <= i)%nat) by lia. assert (T1 := interlacing x th d e q s O ltac:(lia) Rz' Mono Bd).
    assert (T2 := Mono q i Hq Hi). apply Rmult_le_compat_r; [apply Rle_0_sqr|lra].
Qed.
End Ritz.

(* the form of M in the eigenvectors *)
Section Eigen.
Context {H : IPS}.
Variables (M : H -> H) (e : nat -> H) (lam : nat -> R) (q : nat).
Hypothesis Ml : linear M.
Hypothesis Ms : symmetric M.
Hypothesis Mp : forall u, 0 <= ip u (M u).
Hypothesis Le : leading_eigen M e lam q.

Lemma eigen_split : forall u, exists z, (forall i, (i < q)%nat -> ip (e i) z = 0) /\
  ip u u = rsum (fun i => ip (e i) u * ip (e i) u) q + ip z z /\
  ip u (M u) = rsum (fun i => lam i * (ip (e i) u * ip (e i) u)) q + ip z (M z).
Proof.
  destruct Le as [O [N [Eig _]]]. intro u.
  set (c := fun i => ip (e i) u). set (w := lincomb c e q). set (z := sub u w). exists z.
  assert (ew : forall i, (i < q)%nat -> ip (e i) w = c i).
  { intros i Hi. rewrite ip_sym. unfold w. rewrite ip_lincomb, (rsum_one _ q i Hi).
    - destruct (N i Hi) as [E|[E _]]; [rewrite E; ring|]. unfold c. rewrite E, !ip_zero_l. ring.
    - intros j Hj D. rewrite O by assumption. ring. }
  assert (Oz : forall i, (i < q)%nat -> ip (e i) z = 0).
  { intros i Hi. unfold z, sub. rewrite ip_add_r, ip_smul_r, ew by exact Hi. unfold c. ring. }
  assert (E : u = add w z) by (unfold z; apply vext; ips; ring).
  assert (ME : forall i x, (i < q)%nat -> ip (M (e i)) x = lam i * ip (e i) x)
    by (intros i x Hi; rewrite Eig by exact Hi; apply ip_smul).
  assert (Awz : ip (M w) z = 0).
  { unfold w. rewrite (M_lincomb M Ml). apply rsum_zero. intros i Hi. rewrite ME, Oz by exact Hi. ring. }
  assert (wz : ip w z = 0) by (unfold w; rewrite ip_lincomb; apply rsum_zero; intros i Hi; rewrite Oz by exact Hi; ring).
  assert (Aww : ip (M w) w = rsum (fun i => lam i * (c i * c i)) q).
  { unfold w at 1. rewrite (M_lincomb M Ml). apply rsum_ext. intros i Hi. rewrite ME, ew by exact Hi. ring. }
  assert (ww : ip w w = rsum (fun i => c i * c i) q).
  { unfold w at 1. rewrite ip_lincomb. apply rsum_ext. intros i Hi. rewrite ew by exact Hi. ring. }
  split; [exact Oz|].
  change (ip u u = rsum (fun i => c i * c i) q + ip z z /\
          ip u (M u) = rsum (fun i => lam i * (c i * c i)) q + ip z (M z)).
  clearbody c. split.
  - rewrite E, ip_add, !ip_add_r, (ip_sym _ z w), wz, ww. ring.
  - rewrite E, (proj1 Ml), ip_add, !ip_add_r. rewrite <- (Ms w w), <- (Ms w z), (ip_sym _ z (M w)), Awz, Aww. ring.
Qed.

Lemma lam_pos : forall i, (i <= q)%nat -> 0 <= lam i.
Proof. destruct Le as [_ [_ [_ [Mo [L0 _]]]]]. intros i Hi. assert (Z := Mo i q Hi (le_n q)). lra. Qed.

(* bound on the complement of the first k <= q eigenvectors *)
Lemma eigen_upper : forall k, (k <= q)%nat -> forall u, (forall i, (i < k)%nat -> ip (e i) u = 0) ->
  ip u (M u) <= lam k * ip u u.
Proof.
  intros k Hk u Hu. destruct (eigen_split u) as [z [Oz [E1 E2]]].
  destruct Le as [_ [_ [_ [Mo [_ Bd]]]]]. assert (Bz := Bd z Oz). assert (Lq := Mo k q Hk (le_n q)).
  assert (Pz := ip_pos _ z). rewrite E1, E2, Rmult_plus_distr_l, <- rsum_scal.
  apply Rplus_le_compat.
  - apply rsum_le. intros i Hi. destruct (Nat.lt_ge_cases i k) as [L|L].
    + rewrite (Hu i L). lra.
    + apply Rmult_le_compat_r; [apply Rle_0_sqr|]. apply Mo; lia.
  - apply Rle_trans with (1 := Bz). apply Rmult_le_compat_r; lra.
Qed.

(* M >= lam_{k-1} E for the projector E onto the first k eigenvectors *)
Lemma eigen_lower : forall j, (j < q)%nat -> forall u, lam j * en e (S j) u <= ip u (M u).
Proof.
  intros j Hj u. destruct (eigen_split u) as [z [_ [_ E2]]]. rewrite E2. assert (Pz := Mp z).
  destruct Le as [_ [_ [_ [Mo _]]]]. unfold en. rewrite <- rsum_scal.
  replace q with (S j + (q - S j))%nat by lia. rewrite rsum_app.
  assert (R1 : rsum (fun i => lam j * (ip (e i) u * ip (e i) u)) (S j) <=
     rsum (fun i => lam i * (ip (e i) u * ip (e i) u)) (S j)).
  { apply rsum_le. intros i Hi. apply Rmult_le_compat_r; [apply Rle_0_sqr|]. apply Mo; lia. }
  assert (R2 : 0 <= rsum (fun i => lam (S j + i)%nat * (ip (e (S j + i)%nat) u * ip (e (S j + i)%nat) u)) (q - S j)).
  { apply rsum_nonneg. intros i Hi. apply Rmult_le_pos; [apply lam_pos; lia|apply Rle_0_sqr]. }
  lra.
Qed.

Lemma eigen_orthonormal : forall k, (k <= q)%nat -> (forall i, (i < k)%nat -> 0 < lam i) -> orthonormal e k.
Proof.
  destruct Le as [O [N _]]. intros k Hk Pos i j Hi Hj. destruct (Nat.eqb_spec i j) as [->|D].
  - destruct (N j ltac:(lia)) as [E|[_ E]]; [exact E|]. assert (Z := Pos j Hj). lra.
  - apply O; [lia|lia|exact D].
Qed.
End Eigen.

(* ------------------------------------------------------------------ *)
(* Theorem mem                                                          *)
(* ------------------------------------------------------------------ *)

(* K_t + span { y_t, K xh_{t+1} - b, v_{t+1} }, K_t the span of m vectors x *)
Definition restart {H : IPS} (x : nat -> H) (m : nat) (p1 p2 p3 : H) (u : H) : Prop :=
  exists kp c1 c2 c3, span x m kp /\ u = add (add (add kp (smul c1 p1)) (smul c2 p2)) (smul c3 p3).

Definition three {H : IPS} (p1 p2 p3 : H) (j : nat) : H :=
  match j with O => p1 | S O => p2 | _ => p3 end.

Lemma restart_span : forall (H : IPS) (x : nat -> H) m p1 p2 p3,
  fin_dim (restart x m p1 p2 p3) (app x m (three p1 p2 p3)) (m + 3).
Proof.
  intros H x m p1 p2 p3 z. split.
  - intros [kp [c1 [c2 [c3 [Hk ->]]]]].
    repeat apply span_add; [apply span_app_l, Hk| | |]; apply span_smul, span_app_r;
      [exact (span_gen (three p1 p2 p3) 3 0 ltac:(lia))|exact (span_gen (three p1 p2 p3) 3 1 ltac:(lia))
      |exact (span_gen (three p1 p2 p3) 3 2 ltac:(lia))].
  - intro Hz. destruct (span_app_inv _ _ _ _ _ Hz) as [s [z' [Hs [[c Hc] ->]]]].
    assert (Hc' : z' = add (add (add zero (smul (c 0%nat) p1)) (smul (c 1%nat) p2)) (smul (c 2%nat) p3)) by exact Hc.
    exists s, (c 0%nat), (c 1%nat), (c 2%nat). split; [exact Hs|]. rewrite Hc'. apply vext. ips. ring.
Qed.

(* Algorithm 1 with at most q Ritz vectors. At every t the space is either
   kept (Sbar = S_t + span v_{t+1}) or cut back; nothing is assumed about
   when this happens. *)
Definition limited_memory {X H : IPS} (C : X -> Prop) (r : X -> R) (K : X -> H) (Ks : H -> X) (b : H)
    (xm : H -> X) (q : nat) (xh : nat -> X) (y : nat -> H) (Sp : nat -> H -> Prop) : Prop :=
  C (xh 0%nat) /\
  (forall u, Sp 0%nat u <-> span (fun _ => sub (K (xh 0%nat)) b) 1 u) /\
  (forall t, Sp t (y t) /\ forall u, Sp t u -> D r Ks b xm u <= D r Ks b xm (y t)) /\
  (forall t, exists s, 0 <= s <= 1 /\ xh (S t) = segment (xh t) (xm (y t)) s /\
    forall s', 0 <= s' <= 1 -> F r K b (xh (S t)) <= F r K b (segment (xh t) (xm (y t)) s')) /\
  (forall t, let Sbar := Splus (Sp t) (gradD K b xm (y t)) in
    (forall u, Sp (S t) u <-> Sbar u) \/
    (exists x m, leading_ritz (fun u => K (Ks u)) Sbar q x m /\
       forall u, Sp (S t) u <-> restart x m (y t) (sub (K (xh (S t))) b) (gradD K b xm (y t)) u)).

(* rho_k = sigma_{q+1}^2 / sigma_k^2, rho_0 = 0 *)
Definition rhok (lam : nat -> R) (q k : nat) : R := match k with O => 0 | S j => lam q / lam j end.

(* the bound holds for all k <= q with k = 0 or sigma_k > 0 *)
Definition mem_rate (lam : nat -> R) (mu : R) (q : nat) (g : nat -> R) : Prop :=
  forall k, (k <= q)%nat -> (match k with O => True | S j => 0 < lam j end) ->
  forall N, g N <= g 0%nat *
    exp (- ((1 - 2 * rhok lam q k) * INR N - 2 * INR k - / 2) / Theta (1 + lam k / mu)).

Definition mem_count (lam : nat -> R) (mu : R) (q : nat) (g : nat -> R) : Prop :=
  forall N eps, 0 < eps ->
  INR N >= 3 * INR q + 1 + (26/10 * sqrt (1 + lam q / mu) + 1) * ln (/ eps) -> g N <= eps * g 0%nat.

(* the iteration count follows from the bound for a suitable k *)
Lemma count_of_rate : forall lam mu q g, 0 < mu -> 
  (forall i j, (i <= j)%nat -> (j <= q)%nat -> lam j <= lam i) -> 0 <= lam q ->
  0 <= g 0%nat -> (forall N, g N <= g 0%nat) ->
  mem_rate lam mu q g -> mem_count lam mu q g.
Proof.
  intros lam mu q g Hmu Mo L0 G0 Gm Rate N eps He HN.
  destruct (Rle_dec 1 eps) as [L|L]; [assert (Q := Gm N); nra|].
  assert (Ln : 0 < ln (/ eps)).
  { rewrite <- ln_1. apply ln_increasing; [lra|]. rewrite <- Rinv_1. apply Rinv_lt_contravar; lra. }
  set (ell := ln (/ eps)) in *.
  (* k = number of j < q with lam j > 0 and lam j >= 6 lam q *)
  assert (Ex : exists k, (k <= q)%nat /\ (match k with O => True | S j => 0 < lam j /\ 6 * lam q <= lam j end) /\
     lam k <= 6 * lam q).
  { assert (Ind : forall n, (n <= q)%nat ->
      (exists k, (k <= q)%nat /\ (match k with O => True | S j => 0 < lam j /\ 6 * lam q <= lam j end) /\ lam k <= 6 * lam q)
      \/ (match n with O => True | S j => 0 < lam j /\ 6 * lam q <= lam j end)).
    { induction n; intro Hn; [right; exact I|]. destruct (IHn ltac:(lia)) as [Q|Q]; [left; exact Q|].
      destruct (Rle_dec (lam n) (6 * lam q)) as [A|A].
      - left. exists n. split; [lia|]. split; assumption.
      - right. split; lra. }
    destruct (Ind q (le_n q)) as [Q|Q]; [exact Q|]. exists q. split; [lia|]. split; [exact Q|lra]. }
  destruct Ex as [k [Hk [Hj Hl]]].
  assert (Rh : rhok lam q k <= / 6).
  { destruct k as [|j]; simpl; [lra|]. destruct Hj as [J1 J2].
    apply Rmult_le_reg_r with (lam j); [exact J1|]. replace (lam q / lam j * lam j) with (lam q) by (field; lra). lra. }
  assert (Hj' : match k with O => True | S j => 0 < lam j end) by (destruct k; [exact I|apply Hj]).
  apply Rle_trans with (1 := Rate k Hk Hj' N). rewrite Rmult_comm. apply Rmult_le_compat_r; [exact G0|].
  assert (Lk : 0 <= lam k) by (assert (Z := Mo k q Hk (le_n q)); lra).
  assert (Imu : 0 < / mu) by (apply Rinv_0_lt_compat; exact Hmu).
  set (Pk := 1 + lam k / mu). set (Pq := 1 + lam q / mu) in *.
  assert (P1 : 1 <= Pk) by (unfold Pk, Rdiv; assert (0 <= lam k * / mu) by (apply Rmult_le_pos; lra); lra).
  assert (P2 : 1 <= Pq) by (unfold Pq, Rdiv; assert (0 <= lam q * / mu) by (apply Rmult_le_pos; lra); lra).
  assert (P3 : Pk <= 6 * Pq).
  { unfold Pk, Pq, Rdiv. assert (lam k * / mu <= 6 * lam q * / mu) by (apply Rmult_le_compat_r; lra). lra. }
  destruct (Theta_eq Pk P1) as [_ T1]. assert (T2 := Theta_le Pk P1).
  assert (S1 : sqrt (Pk / 2) <= 26/10 * (2/3) * sqrt Pq).
  { assert (Sp0 := sqrt_pos Pq). rewrite <- (sqrt_square (26/10 * (2/3) * sqrt Pq)) by lra.
    apply sqrt_le_1; [lra|apply Rle_0_sqr|].
    replace (26/10*(2/3)*sqrt Pq*(26/10*(2/3)*sqrt Pq)) with (26/10*(2/3)*(26/10*(2/3))*(sqrt Pq*sqrt Pq)) by ring.
    rewrite sqrt_sqrt by lra. lra. }
  assert (N0 := pos_INR N). assert (Kq : INR k <= INR q) by (apply le_INR; exact Hk).
  assert (K0 := pos_INR k).
  assert (Key : Theta Pk * ell <= (1 - 2 * rhok lam q k) * INR N - 2 * INR k - / 2).
  { assert (E1 : Theta Pk * ell <= (26/10*(2/3) * sqrt Pq + 1/2) * ell) by (apply Rmult_le_compat_r; lra).
    assert (E2 : 2/3 * INR N <= (1 - 2 * rhok lam q k) * INR N) by (apply Rmult_le_compat_r; lra).
    lra. }
  assert (LE : - ((1 - 2 * rhok lam q k) * INR N - 2 * INR k - / 2) / Theta Pk <= ln eps).
  { replace (ln eps) with (- ell) by (unfold ell; rewrite ln_Rinv by exact He; ring).
    apply Rmult_le_reg_l with (Theta Pk); [lra|].
    replace (Theta Pk * (- ((1 - 2 * rhok lam q k) * INR N - 2 * INR k - / 2) / Theta Pk))
      with (- ((1 - 2 * rhok lam q k) * INR N - 2 * INR k - / 2)) by (field; lra). lra. }
  rewrite <- (exp_ln eps He) at 1.
  destruct (Rle_lt_or_eq_dec _ _ LE) as [LT|EQ]; [apply Rlt_le, exp_increasing; exact LT|rewrite EQ; lra].
Qed.

(* the same without the first gap; d = D(ystar) - L_1 *)
Definition mem_free (lam : nat -> R) (mu : R) (q : nat) (g : nat -> R) (d : R) : Prop :=
  forall k, (k <= q)%nat -> (match k with O => True | S j => 0 < lam j end) -> 2 * rhok lam q k < 1 ->
  forall N, 2 * INR k + 5 / 2 <= (1 - 2 * rhok lam q k) * INR N ->
  g N <= 2 * (INR k + 1) / (1 - 2 * rhok lam q k) * (1 + lam k / mu) * d *
    exp (- ((1 - 2 * rhok lam q k) * INR N - 2 * INR k - 5 / 2) / Theta (1 + lam k / mu)).

Definition mem_relative (lam : nat -> R) (mu : R) (q : nat) (g : nat -> R) (W : R) : Prop :=
  forall N eps, 0 < eps <= 1 ->
  INR N >= 3 * INR q + 4 + (26/10 * sqrt (1 + lam q / mu) + 1) * ln (18 * (INR q + 1) * (1 + lam q / mu) / eps) ->
  g N <= eps * W.

Lemma count_of_free : forall lam mu q g d W, 0 < mu ->
  (forall i j, (i <= j)%nat -> (j <= q)%nat -> lam j <= lam i) -> 0 <= lam q ->
  0 <= d <= W -> mem_free lam mu q g d -> mem_relative lam mu q g W.
Proof.
  intros lam mu q g d W Hmu Mo L0 Hd Rate N eps He HN.
  assert (Ex : exists k, (k <= q)%nat /\ (match k with O => True | S j => 0 < lam j /\ 6 * lam q <= lam j end) /\
     lam k <= 6 * lam q).
  { assert (Ind : forall n, (n <= q)%nat ->
      (exists k, (k <= q)%nat /\ (match k with O => True | S j => 0 < lam j /\ 6 * lam q <= lam j end) /\ lam k <= 6 * lam q)
      \/ (match n with O => True | S j => 0 < lam j /\ 6 * lam q <= lam j end)).
    { induction n; intro Hn; [right; exact I|]. destruct (IHn ltac:(lia)) as [Q|Q]; [left; exact Q|].
      destruct (Rle_dec (lam n) (6 * lam q)) as [A|A].
      - left. exists n. split; [lia|]. split; assumption.
      - right. split; lra. }
    destruct (Ind q (le_n q)) as [Q|Q]; [exact Q|]. exists q. split; [lia|]. split; [exact Q|lra]. }
  destruct Ex as [k [Hk [Hj Hl]]].
  assert (Rh0 : 0 <= rhok lam q k).
  { destruct k as [|j]; simpl; [lra|]. destruct Hj as [J1 J2]. apply Rmult_le_pos; [exact L0|apply Rlt_le, Rinv_0_lt_compat, J1]. }
  assert (Rh : rhok lam q k <= / 6).
  { destruct k as [|j]; simpl; [lra|]. destruct Hj as [J1 J2].
    apply Rmult_le_reg_r with (lam j); [exact J1|]. replace (lam q / lam j * lam j) with (lam q) by (field; lra). lra. }
  assert (Hj' : match k with O => True | S j => 0 < lam j end) by (destruct k; [exact I|apply Hj]).
  assert (Lk : 0 <= lam k) by (assert (Z := Mo k q Hk (le_n q)); lra).
  assert (Imu : 0 < / mu) by (apply Rinv_0_lt_compat; exact Hmu).
  assert (Rt := Rate k Hk Hj' ltac:(lra) N).
  set (Pk := 1 + lam k / mu) in *. set (Pq := 1 + lam q / mu) in *. set (w := 1 - 2 * rhok lam q k) in *.
  assert (P1 : 1 <= Pk) by (unfold Pk, Rdiv; assert (0 <= lam k * / mu) by (apply Rmult_le_pos; lra); lra).
  assert (P2 : 1 <= Pq) by (unfold Pq, Rdiv; assert (0 <= lam q * / mu) by (apply Rmult_le_pos; lra); lra).
  assert (P3 : Pk <= 6 * Pq).
  { unfold Pk, Pq, Rdiv. assert (lam k * / mu <= 6 * lam q * / mu) by (apply Rmult_le_compat_r; lra). lra. }
  destruct (Theta_eq Pk P1) as [_ Th1]. assert (Th2 := Theta_le Pk P1).
  assert (S1 : sqrt (Pk / 2) <= 26/10 * (2/3) * sqrt Pq).
  { assert (Sp0 := sqrt_pos Pq). rewrite <- (sqrt_square (26/10 * (2/3) * sqrt Pq)) by lra.
    apply sqrt_le_1; [lra|apply Rle_0_sqr|].
    replace (26/10*(2/3)*sqrt Pq*(26/10*(2/3)*sqrt Pq)) with (26/10*(2/3)*(26/10*(2/3))*(sqrt Pq*sqrt Pq)) by ring.
    rewrite sqrt_sqrt by lra. lra. }
  assert (N0 := pos_INR N). assert (Kq : INR k <= INR q) by (apply le_INR; exact Hk).
  assert (K0 := pos_INR k).
  set (c := 18 * (INR q + 1) * Pq) in *.
  assert (C2 : 1 < c) by (unfold c; nra).
  assert (Cp : 0 < c / eps) by (apply Rmult_lt_0_compat; [lra|apply Rinv_0_lt_compat; lra]).
  assert (Ce : 1 < c / eps).
  { apply Rmult_lt_reg_r with eps; [lra|]. unfold Rdiv. rewrite Rmult_assoc, Rinv_l by lra. lra. }
  assert (Ln : 0 < ln (c / eps)) by (rewrite <- ln_1; apply ln_increasing; lra).
  set (ell := ln (c / eps)) in *.
  assert (W0 : 2/3 <= w) by (unfold w; lra).
  assert (Key : Theta Pk * ell <= w * INR N - 2 * INR k - 5 / 2).
  { assert (E1 : Theta Pk * ell <= (26/10*(2/3) * sqrt Pq + 1/2) * ell) by (apply Rmult_le_compat_r; lra).
    assert (E2 : 2/3 * INR N <= w * INR N) by (apply Rmult_le_compat_r; lra).
    lra. }
  assert (Pos : 0 <= Theta Pk * ell) by (apply Rmult_le_pos; lra).
  apply Rle_trans with (1 := Rt ltac:(lra)).
  assert (LE : - (w * INR N - 2 * INR k - 5 / 2) / Theta Pk <= - ell).
  { apply Rmult_le_reg_l with (Theta Pk); [lra|].
    replace (Theta Pk * (- (w * INR N - 2 * INR k - 5 / 2) / Theta Pk))
      with (- (w * INR N - 2 * INR k - 5 / 2)) by (field; lra). lra. }
  assert (LX : exp (- (w * INR N - 2 * INR k - 5 / 2) / Theta Pk) <= eps / c).
  { apply Rle_trans with (exp (- ell)).
    - destruct (Rle_lt_or_eq_dec _ _ LE) as [LT|EQ]; [apply Rlt_le, exp_increasing; exact LT|rewrite EQ; lra].
    - unfold ell. rewrite exp_Ropp, exp_ln by exact Cp. right. field. lra. }
  assert (Iw : 0 < / w <= 3 / 2).
  { split; [apply Rinv_0_lt_compat; lra|]. apply Rmult_le_reg_r with w; [lra|]. rewrite Rinv_l by lra. lra. }
  assert (A1 : 2 * (INR k + 1) / w * Pk <= c).
  { unfold c. apply Rle_trans with (3 * (INR k + 1) * Pk).
    - apply Rmult_le_compat_r; [lra|]. unfold Rdiv. nra.
    - apply Rle_trans with (3 * (INR k + 1) * (6 * Pq)); [apply Rmult_le_compat_l; lra|].
      replace (18 * (INR q + 1) * Pq) with (3 * (INR q + 1) * (6 * Pq)) by ring. apply Rmult_le_compat_r; lra. }
  assert (A0 : 0 <= 2 * (INR k + 1) / w * Pk) by (apply Rmult_le_pos; [unfold Rdiv; apply Rmult_le_pos; lra|lra]).
  apply Rle_trans with (c * d * (eps / c)).
  - apply Rmult_le_compat; [apply Rmult_le_pos; lra|apply Rlt_le, exp_pos| |exact LX].
    apply Rmult_le_compat_r; lra.
  - replace (c * d * (eps / c)) with (eps * d) by (field; lra). apply Rmult_le_compat_l; lra.
Qed.

Section Method.
Context {X H : IPS}.
Variables (C : X -> Prop) (r : X -> R) (K : X -> H) (Ks : H -> X) (b : H) (xm : H -> X).
Hypothesis Klin : linop K.
Hypothesis Kadj : adjoint K Ks.
Hypothesis Hxm : model_minimizer C r Ks xm.
Hypothesis Sc0 : strongly_convex_on C r 0.
Variables (mu : R) (q : nat) (xh : nat -> X) (y : nat -> H) (Sp : nat -> H -> Prop).
Hypothesis Hmu : 0 < mu.
Hypothesis upp : upper_bound (fD r Ks b xm) (gfD K b xm) (fun u => smul (/ mu) (K (Ks u))).
Hypothesis Alg : limited_memory C r K Ks b xm q xh y Sp.

Let M := fun u => K (Ks u).

Lemma KK_linear : linear M.
Proof.
  assert (L := B_linear K Ks Klin Kadj 1). unfold linear in L. destruct L as [L1 L2].
  unfold M. split; intros.
  - rewrite <- (smul_one _ (K (Ks (add u v)))), L1, !smul_one. reflexivity.
  - rewrite <- (smul_one _ (K (Ks (smul c u)))), L2, smul_one. reflexivity.
Qed.
Lemma KK_symmetric : symmetric M.
Proof. intros u w. unfold M. rewrite Kadj, (ip_sym _ u (K (Ks w))), Kadj. apply ip_sym. Qed.
Lemma KK_form : forall u, ip u (M u) = ip (Ks u) (Ks u).
Proof. intro u. unfold M. rewrite ip_sym. apply Kadj. Qed.

(* the spaces S_t have finite dimension and contain what (facts) requires *)
Lemma lm_facts : forall t, (exists u n, fin_dim (Sp t) u n) /\ Sp t (resid K b xh t).
Proof.
  destruct Alg as [_ [S0 [Du [Pr Up]]]]. induction t.
  - split; [exists (fun _ => sub (K (xh 0%nat)) b), 1%nat; exact S0|]. apply S0. exact (span_last (fun _ => sub (K (xh 0%nat)) b) 0).
  - destruct IHt as [[u [n E]] Rt]. set (w := gradD K b xm (y t)).
    assert (Fs : fin_dim (Splus (Sp t) w) (app u n (fun _ => w)) (n + 1)).
    { intro x. split.
      - intros [s [c [Hs ->]]]. apply span_add; [apply span_app_l, E, Hs|]. apply span_smul, span_app_r.
        exact (span_last (fun _ : nat => w) 0).
      - intro Hx. destruct (span_app_inv _ _ _ _ _ Hx) as [s [z [Hs [[c Hz] ->]]]]. simpl in Hz.
        exists s, (c 0%nat). split; [apply E, Hs|]. rewrite Hz. apply vext. ips. ring. }
    destruct (Up t) as [Kp|[x [m [Ri Re]]]].
    + split; [exists (app u n (fun _ => w)), (n+1)%nat; intro x; rewrite Kp; apply Fs|].
      apply Kp. destruct (Pr t) as [s [_ [E1 _]]].
      exists (add (smul (1 - s) (resid K b xh t)) (smul s (y t))), s. split.
      * apply E, span_add; apply span_smul, E; [exact Rt|apply Du].
      * unfold resid, w, gradD. rewrite E1. unfold segment. rewrite (proj1 Klin), !(proj2 Klin).
        apply vext. ips. ring.
    + split.
      * eexists. eexists. intro z. rewrite Re. apply restart_span.
      * apply Re. exists zero, 0, 1, 0. split; [apply span_zero|]. unfold resid. apply vext. ips. ring.
Qed.

Lemma lm_keep : forall t, keeps K b xm xh y Sp t.
Proof.
  intro t. split; [|split; [|apply (lm_facts (S t))]]; destruct Alg as [_ [_ [Du [_ Up]]]];
    destruct (Up t) as [Kp|[x [m [_ Re]]]].
  - apply Kp. exists (y t), 0. split; [apply Du|]. apply vext. ips. ring.
  - apply Re. exists zero, 1, 0, 0. split; [apply span_zero|]. apply vext. ips. ring.
  - apply Kp. destruct (lm_facts t) as [[u [n E]] _]. exists zero, 1. split; [apply E, span_zero|]. apply vext. ips. ring.
  - apply Re. exists zero, 0, 0, 1. split; [apply span_zero|]. apply vext. ips. ring.
Qed.

Lemma lm_inside : forall t u, Sp (S t) u -> Splus (Sp t) (gradD K b xm (y t)) u.
Proof.
  intros t u Hu. destruct (lm_facts t) as [[f [n E]] Rt]. destruct Alg as [_ [_ [Du [Pr Up]]]].
  destruct (Up t) as [Kp|[x [m [Ri Re]]]]; [apply Kp, Hu|].
  apply Re in Hu. destruct Hu as [kp [c1 [c2 [c3 [Hk ->]]]]].
  destruct Ri as [d [th [Em [_ [Ex _]]]]].
  assert (Hk' : Splus (Sp t) (gradD K b xm (y t)) kp) by (apply Ex, (span_mono x m d); [lia|exact Hk]).
  destruct Hk' as [s0 [c0 [Hs0 ->]]]. destruct (Pr t) as [s [_ [E1 _]]].
  exists (add s0 (add (smul (c1 + c2 * s) (y t)) (smul (c2 * (1 - s)) (resid K b xh t)))), (c0 + c2 * s + c3). split.
  - apply E. apply span_add; [apply E, Hs0|]. apply span_add; apply span_smul, E; [apply Du|exact Rt].
  - unfold resid, gradD. rewrite E1. unfold segment. rewrite (proj1 Klin), !(proj2 Klin). apply vext. ips. ring.
Qed.

Variables (e : nat -> H) (lam : nat -> R).
Hypothesis Le : leading_eigen M e lam q.

(* directions that are discarded are nearly orthogonal to the first k
   eigenvectors *)
Lemma lm_discard : forall k, (k <= q)%nat -> (match k with O => True | S j => 0 < lam j end) ->
  forall t x, Splus (Sp t) (gradD K b xm (y t)) x -> (forall s, Sp (S t) s -> ip s x = 0) ->
  en e k x <= rhok lam q k * ip x x.
Proof.
  intros k Hk Pk t z Hz Oz. destruct Alg as [_ [_ [_ [_ Up]]]].
  destruct (Up t) as [Kp|[x [m [Ri Re]]]].
  - assert (Z : z = zero) by (apply ip_def, Oz, Kp, Hz). rewrite Z, ip_zero_l, Rmult_0_r. right.
    unfold en. apply rsum_zero. intros. rewrite ip_zero_r. ring.
  - destruct k as [|j]; [unfold en; simpl; lra|]. simpl rhok.
    assert (Q := ritz_property M KK_linear _ q x m e (lam q) Ri (proj2 (proj2 (proj2 (proj2 (proj2 Le))))) z Hz).
    assert (Q1 : ip z (M z) <= lam q * ip z z).
    { apply Q. intros i Hi. apply Oz, Re. exists (x i), 0, 0, 0.
      split; [apply span_gen, Hi|]. apply vext. ips. ring. }
    assert (Mpos : forall u, 0 <= ip u (M u)) by (intro u; rewrite KK_form; apply ip_pos).
    assert (Q2 := eigen_lower M e lam q KK_linear KK_symmetric Mpos Le j ltac:(lia) z).
    apply Rmult_le_reg_l with (lam j); [exact Pk|].
    replace (lam j * (lam q / lam j * ip z z)) with (lam q * ip z z) by (field; lra). lra.
Qed.

Theorem memory_method : 
  (forall x, C x -> forall N, F r K b (xh N) - F r K b x <= gap r K Ks b xm xh y N) /\
  mem_rate lam mu q (gap r K Ks b xm xh y) /\
  mem_count lam mu q (gap r K Ks b xm xh y) /\
  forall ystar, (forall u, D r Ks b xm u <= D r Ks b xm ystar) ->
    mem_free lam mu q (gap r K Ks b xm xh y) (D r Ks b xm ystar - D r Ks b xm (y 0%nat)) /\
    forall x, C x -> mem_relative lam mu q (gap r K Ks b xm xh y) (F r K b x - r (xm zero)).
Proof.
  assert (Fin := fun t => proj1 (lm_facts t)). assert (Res0 := proj2 (lm_facts 0)).
  assert (Keep := lm_keep). assert (Ins := lm_inside). assert (Disc := lm_discard).
  assert (Alg' := Alg). destruct Alg' as [C0 [S0 [Du [Pr _]]]].
  assert (Bl : linear (fun u => smul (/ mu) (K (Ks u)))) by (apply B_linear; assumption).
  assert (Imu : 0 < / mu) by (apply Rinv_0_lt_compat; exact Hmu).
  assert (Both : forall k, (k <= q)%nat -> (match k with O => True | S j => 0 < lam j end) ->
    forall N, gap r K Ks b xm xh y N <= gap r K Ks b xm xh y 0%nat *
      exp (- ((1 - 2 * rhok lam q k) * INR N - 2 * INR k - / 2) / Theta (1 + lam k / mu)) /\
    (2 * rhok lam q k < 1 -> forall ystar, (forall u, D r Ks b xm u <= D r Ks b xm ystar) ->
     2 * INR k + 5 / 2 <= (1 - 2 * rhok lam q k) * INR N ->
     gap r K Ks b xm xh y N <= 2 * (INR k + 1) / (1 - 2 * rhok lam q k) * (1 + lam k / mu) *
       (D r Ks b xm ystar - D r Ks b xm (y 0%nat)) *
       exp (- ((1 - 2 * rhok lam q k) * INR N - 2 * INR k - 5 / 2) / Theta (1 + lam k / mu)))).
  { intros k Hk Pk N.
    assert (Lk := lam_pos M e lam q Le k Hk). assert (Lq := lam_pos M e lam q Le q (le_n q)).
    assert (HP : 1 <= 1 + lam k / mu) by (unfold Rdiv; assert (0 <= lam k * / mu) by (apply Rmult_le_pos; lra); lra).
    assert (Pi : forall i, (i < k)%nat -> 0 < lam i).
    { intros i Hi. destruct k as [|j]; [lia|]. destruct Le as [_ [_ [_ [Mo _]]]].
      assert (Z := Mo i j ltac:(lia) ltac:(lia)). lra. }
    assert (He := eigen_orthonormal M e lam q Le k Hk Pi).
    assert (Hout : forall u, (forall i, (i < k)%nat -> ip (e i) u = 0) ->
       ip u (smul (/ mu) (K (Ks u))) <= (1 + lam k / mu - 1) * ip u u).
    { intros u Hu. assert (Q := eigen_upper M e lam q KK_linear KK_symmetric Le k Hk u Hu).
      rewrite ip_smul_r. change (K (Ks u)) with (M u).
      replace ((1 + lam k / mu - 1) * ip u u) with (/ mu * (lam k * ip u u)) by (field; lra).
      apply Rmult_le_compat_l; lra. }
    assert (Rh : 0 <= rhok lam q k).
    { destruct k as [|j]; simpl; [lra|]. apply Rmult_le_pos; [exact Lq|]. apply Rlt_le, Rinv_0_lt_compat, Pk. }
    split.
    - exact (memory_core C r K Ks b xm Klin Kadj Hxm Sc0 _ Bl upp xh y Sp C0 Res0 Fin Du Pr Keep e k
        (1 + lam k / mu) HP He Hout (rhok lam q k) Rh Ins (Disc k Hk Pk) S0 N).
    - intros Hr ystar Hs HN.
      assert (Q := memory_free C r K Ks b xm Klin Kadj Hxm Sc0 _ Bl upp xh y Sp C0 Res0 Fin Du Pr Keep e k
        (1 + lam k / mu) HP He Hout (rhok lam q k) Rh Ins (Disc k Hk Pk) S0 Hr ystar
        (fun u => Ropp_le_contravar _ _ (Hs u)) N HN).
      unfold fD in Q. replace (D r Ks b xm ystar - D r Ks b xm (y 0%nat))
        with (- D r Ks b xm (y 0%nat) - - D r Ks b xm ystar) by ring. exact Q. }
  assert (Rate : mem_rate lam mu q (gap r K Ks b xm xh y)) by (intros k Hk Pk N; apply (Both k Hk Pk N)).
  assert (Gp := lm_pos C r K Ks b xm Kadj Hxm Sc0 xh y C0 Pr).
  split; [|split; [exact Rate|split]].
  - intros x Cx N. assert (Q := weak_duality C r K Ks b xm Kadj Hxm x (y N) Cx). unfold gap. lra.
  - apply count_of_rate; [exact Hmu|apply Le|apply Le|apply Gp| |exact Rate].
    intro N. assert (Q := lm_mono C r K Ks b xm Klin Kadj Hxm Sc0 _ Bl upp xh y Sp C0 Res0 Fin Du Pr Keep 0 N).
    rewrite Nat.add_0_r in Q. exact Q.
  - intros ystar Hs.
    assert (Free : mem_free lam mu q (gap r K Ks b xm xh y) (D r Ks b xm ystar - D r Ks b xm (y 0%nat)))
      by (intros k Hk Pk Hr N HN; apply (Both k Hk Pk N); assumption).
    split; [exact Free|]. intros x Cx.
    apply (count_of_free lam mu q _ (D r Ks b xm ystar - D r Ks b xm (y 0%nat)));
      [exact Hmu|apply Le|apply Le| |exact Free].
    split; [specialize (Hs (y 0%nat)); lra|].
    assert (W := weak_duality C r K Ks b xm Kadj Hxm x ystar Cx).
    assert (W0 := proj2 (Du 0%nat) zero (proj2 (S0 zero) (span_zero _ _))).
    assert (E : D r Ks b xm zero = r (xm zero)).
    { unfold D. rewrite (ip_sym _ (Ks zero)), <- Kadj. ips. ring. }
    lra.
Qed.

(* after a reset the space has at most q + 3 dimensions *)
Lemma dim_after_reset : forall t x m,
  leading_ritz (fun u => K (Ks u)) (Splus (Sp t) (gradD K b xm (y t))) q x m ->
  (forall u, Sp (S t) u <-> restart x m (y t) (sub (K (xh (S t))) b) (gradD K b xm (y t)) u) ->
  exists f n, (n <= q + 3)%nat /\ fin_dim (Sp (S t)) f n.
Proof.
  intros t x m [d [th [Em _]]] Re. eexists. exists (m + 3)%nat. split; [lia|].
  intro z. rewrite Re. apply restart_span.
Qed.
End Method.

(* logarithmic form of a rate *)
Lemma log_form : forall g0 gN z T, 0 < gN -> gN <= g0 * exp (- z / T) -> z / T <= ln (g0 / gN).
Proof.
  intros g0 gN z T Hg H. assert (E := exp_pos (- z / T)).
  assert (G0 : 0 < g0).
  { destruct (Rlt_le_dec 0 g0) as [Q|Q]; [exact Q|exfalso].
    assert (g0 * exp (- z / T) <= 0 * exp (- z / T)) by (apply Rmult_le_compat_r; lra). lra. }
  assert (L : ln gN <= ln (g0 * exp (- z / T))).
  { destruct (Rle_lt_or_eq_dec _ _ H) as [Q|Q]; [apply Rlt_le, ln_increasing; assumption|rewrite Q; lra]. }
  rewrite ln_mult, ln_exp in L by assumption.
  unfold Rdiv at 2. rewrite ln_mult, ln_Rinv by (try apply Rinv_0_lt_compat; assumption).
  unfold Rdiv in *. lra.
Qed.

(* Theorem mem, r mu-strongly convex: (A) with B = K K^T / mu is proved *)
Theorem mem_strongly_convex :
  forall (X H : IPS) (C : X -> Prop) (r : X -> R) (K : X -> H) (Ks : H -> X) (b : H)
         (xm : H -> X) (mu : R) (q : nat) (xh : nat -> X) (y : nat -> H) (Sp : nat -> H -> Prop)
         (e : nat -> H) (lam : nat -> R),
  linop K -> adjoint K Ks ->
  0 < mu -> strongly_convex_on C r mu ->
  model_minimizer C r Ks xm ->
  limited_memory C r K Ks b xm q xh y Sp ->
  leading_eigen (fun u => K (Ks u)) e lam q ->
  let g := gap r K Ks b xm xh y in
  (forall x, C x -> forall N, F r K b (xh N) - F r K b x <= g N) /\
  (forall k, (k <= q)%nat -> (match k with O => True | S j => 0 < lam j end) ->
     forall N,
       g N <= g 0%nat * exp (- ((1 - 2 * rhok lam q k) * INR N - 2 * INR k - / 2) / Theta (1 + lam k / mu)) /\
       (0 < g N -> ((1 - 2 * rhok lam q k) * INR N - 2 * INR k - / 2) / Theta (1 + lam k / mu) <= ln (g 0%nat / g N))) /\
  (forall N eps, 0 < eps ->
     INR N >= 3 * INR q + 1 + (26/10 * sqrt (1 + lam q / mu) + 1) * ln (/ eps) -> g N <= eps * g 0%nat) /\
  (* the bounds without the first gap *)
  forall ystar, (forall u, D r Ks b xm u <= D r Ks b xm ystar) ->
    mem_free lam mu q g (D r Ks b xm ystar - D r Ks b xm (y 0%nat)) /\
    forall x, C x -> mem_relative lam mu q g (F r K b x - r (xm zero)).
Proof.
  intros X H C r K Ks b xm mu q xh y Sp e lam Kl Ka Hmu Sc Hx Al Le.
  destruct (memory_method C r K Ks b xm Kl Ka Hx (sc_weaken X C r mu (Rlt_le _ _ Hmu) Sc) mu q xh y Sp Hmu
    (fD_upper C r K Ks b xm Ka Hx mu Hmu Sc) Al e lam Le) as [Q1 [Q2 [Q3 Q4]]].
  intro g. split; [exact Q1|]. split; [|split; [exact Q3|exact Q4]].
  intros k Hk Pk N. assert (Q := Q2 k Hk Pk N). split; [exact Q|]. intro Hg. exact (log_form _ _ _ _ Hg Q).
Qed.

(* Theorem mem as in the paper: (A) holds with B = K K^T / mu, r convex *)
Theorem mem_A :
  forall (X H : IPS) (C : X -> Prop) (r : X -> R) (K : X -> H) (Ks : H -> X) (b : H)
         (xm : H -> X) (gpsi : H -> H) (mu : R) (q : nat) (xh : nat -> X) (y : nat -> H) (Sp : nat -> H -> Prop)
         (e : nat -> H) (lam : nat -> R),
  linop K -> adjoint K Ks ->
  0 < mu -> strongly_convex_on C r 0 ->
  model_minimizer C r Ks xm ->
  has_gradient (psi_dual r Ks xm) gpsi ->
  convex (fun u => / 2 * ip u (smul (/ mu) (K (Ks u))) - psi_dual r Ks xm u) ->
  limited_memory C r K Ks b xm q xh y Sp ->
  leading_eigen (fun u => K (Ks u)) e lam q ->
  let g := gap r K Ks b xm xh y in
  (forall x, C x -> forall N, F r K b (xh N) - F r K b x <= g N) /\
  (forall k, (k <= q)%nat -> (match k with O => True | S j => 0 < lam j end) ->
     forall N,
       g N <= g 0%nat * exp (- ((1 - 2 * rhok lam q k) * INR N - 2 * INR k - / 2) / Theta (1 + lam k / mu)) /\
       (0 < g N -> ((1 - 2 * rhok lam q k) * INR N - 2 * INR k - / 2) / Theta (1 + lam k / mu) <= ln (g 0%nat / g N))) /\
  (forall N eps, 0 < eps ->
     INR N >= 3 * INR q + 1 + (26/10 * sqrt (1 + lam q / mu) + 1) * ln (/ eps) -> g N <= eps * g 0%nat) /\
  (* the bounds without the first gap *)
  forall ystar, (forall u, D r Ks b xm u <= D r Ks b xm ystar) ->
    mem_free lam mu q g (D r Ks b xm ystar - D r Ks b xm (y 0%nat)) /\
    forall x, C x -> mem_relative lam mu q g (F r K b x - r (xm zero)).
Proof.
  intros X H C r K Ks b xm gpsi mu q xh y Sp e lam Kl Ka Hmu Sc0 Hx Dp HA Al Le.
  assert (upp : upper_bound (fD r Ks b xm) (gfD K b xm) (fun u => smul (/ mu) (K (Ks u)))).
  { apply (upper_of_A C r K Ks b xm Ka Hx gpsi _ Dp); [apply B_linear; assumption| |exact HA].
    intros u w. rewrite ip_smul, ip_smul_r, Ka. f_equal. rewrite (ip_sym _ u (K (Ks w))), Ka. apply ip_sym. }
  destruct (memory_method C r K Ks b xm Kl Ka Hx Sc0 mu q xh y Sp Hmu upp Al e lam Le) as [Q1 [Q2 [Q3 Q4]]].
  intro g. split; [exact Q1|]. split; [|split; [exact Q3|exact Q4]].
  intros k Hk Pk N. assert (Q := Q2 k Hk Pk N). split; [exact Q|]. intro Hg. exact (log_form _ _ _ _ Hg Q).
Qed.

Print Assumptions mem_strongly_convex.
Print Assumptions mem_A.
