(* ==================================================================
   Corollary extra (additional directions) and Proposition proxstep.

   Algorithm 1 with full memory, changed as in the corollary: S_1 is any
   subspace with the first residual; in an iteration that is not regular
   S_{t+1} is any subspace that contains S_t, and xh_{t+1} is any point
   with F(xh_{t+1}) <= F(xh_t) and K xh_{t+1} - b in S_{t+1}. In a regular
   iteration the residual enters S_{t+1}, other vectors may enter, too, and
   xh_{t+1} comes from the line search of Algorithm 1.

   Main results
     extra_A, extra_strongly_convex   if N' of the first N iterations are
                                      regular, (rate) and (ratedual) hold
                                      with E_k(N') in place of E_k(N)
     half_regular                     every second iteration regular
     algorithm_extended               Algorithm 1 is the case that all
                                      iterations are regular
     proximal_step                    Proposition proxstep

   Additional hypothesis compared with the paper: a maximizer of D exists.
   (In a Hilbert space this follows from the strong concavity of D. The
   spaces here need not be complete.) The index t stands for t+1 of the
   paper, as in Gap.v.
   ================================================================== *)
Require Import Reals Lra Lia Psatz Arith Bool.
Require Import Outliers Gap Spectrum.
Open Scope R_scope.

Definition subspace {H : IPS} (S : H -> Prop) : Prop :=
  S zero /\ (forall u w, S u -> S w -> S (add u w)) /\ (forall c u, S u -> S (smul c u)).

(* number of regular iterations among the first N *)
Fixpoint count (reg : nat -> bool) (N : nat) : nat :=
  match N with O => O | S n => ((if reg n then 1 else 0) + count reg n)%nat end.

Definition extended {X H : IPS} (C : X -> Prop) (r : X -> R) (K : X -> H) (Ks : H -> X) (b : H)
    (xm : H -> X) (reg : nat -> bool) (xh : nat -> X) (y : nat -> H) (Sp : nat -> H -> Prop) : Prop :=
  C (xh 0%nat) /\ Sp 0%nat (sub (K (xh 0%nat)) b) /\
  (forall t, subspace (Sp t)) /\
  (forall t u, Sp t u -> Sp (S t) u) /\
  (forall t, Sp t (y t) /\ forall u, Sp t u -> D r Ks b xm u <= D r Ks b xm (y t)) /\
  (forall t, reg t = true ->
     Sp (S t) (gradD K b xm (y t)) /\
     exists s, 0 <= s <= 1 /\ xh (S t) = segment (xh t) (xm (y t)) s /\
       forall s', 0 <= s' <= 1 -> F r K b (xh (S t)) <= F r K b (segment (xh t) (xm (y t)) s')) /\
  (forall t, reg t = false ->
     C (xh (S t)) /\ F r K b (xh (S t)) <= F r K b (xh t) /\ Sp (S t) (sub (K (xh (S t))) b)).

(* the regular iterations before N, in increasing order *)
Lemma enumeration : forall reg N, exists tt : nat -> nat,
  (forall i, (i < count reg N)%nat -> (tt i < N)%nat /\ reg (tt i) = true) /\
  (forall i j, (i < j)%nat -> (j < count reg N)%nat -> (tt i < tt j)%nat).
Proof.
  intros reg N. induction N as [|N [tt [I1 I2]]].
  - exists (fun i => i). simpl. split; intros; lia.
  - simpl. destruct (reg N) eqn:E; simpl.
    + exists (fun i => if (i <? count reg N)%nat then tt i else N). split.
      * intros i Hi. destruct (Nat.ltb_spec i (count reg N)) as [L|L].
        -- destruct (I1 i L). split; [lia|assumption].
        -- split; [lia|exact E].
      * intros i j Hij Hj. destruct (Nat.ltb_spec i (count reg N)) as [L|L]; [|lia].
        destruct (Nat.ltb_spec j (count reg N)) as [L2|L2]; [apply I2; assumption|]. apply I1, L.
    + exists tt. split; [|exact I2]. intros i Hi. destruct (I1 i Hi). split; [lia|assumption].
Qed.

Section Extra.
Context {X H : IPS}.
Variables (C : X -> Prop) (r : X -> R) (K : X -> H) (Ks : H -> X) (b : H) (xm : H -> X).
Hypothesis Klin : linop K.
Hypothesis Kadj : adjoint K Ks.
Hypothesis Hxm : model_minimizer C r Ks xm.
Hypothesis Sc0 : strongly_convex_on C r 0.
Variable B : H -> H.
Hypothesis Blin : linear B.
Hypothesis upp : upper_bound (fD r Ks b xm) (gfD K b xm) B.
Variables (reg : nat -> bool) (xh : nat -> X) (y : nat -> H) (Sp : nat -> H -> Prop).
Hypothesis Alg : extended C r K Ks b xm reg xh y Sp.

Let gr := gfD K b xm.
Let fd := fD r Ks b xm.
Let FF := F r K b.
Let DD := D r Ks b xm.
Let gp := gap r K Ks b xm xh y.
Let low : lower_bound fd gr := fD_lower C r K Ks b xm Kadj Hxm.

Lemma ex_sub : forall t, subspace (Sp t).
Proof. apply Alg. Qed.

Lemma ex_mono : forall t s u, (t <= s)%nat -> Sp t u -> Sp s u.
Proof. intros t s u L Hu. induction L; [exact Hu|]. apply Alg, IHL. Qed.

Lemma ex_dom : forall t, C (xh t).
Proof.
  destruct Alg as [C0 [_ [_ [_ [_ [Rg Nr]]]]]]. induction t; [exact C0|].
  destruct (reg t) eqn:E; [|apply (Nr t E)].
  destruct (Rg t E) as [_ [s [Hs [-> _]]]]. apply (Sc0 _ _ s IHt (proj1 (Hxm (y t))) Hs).
Qed.

Lemma ex_res : forall t, Sp t (sub (K (xh t)) b).
Proof.
  destruct Alg as [_ [R0 [_ [Mo [Du [Rg Nr]]]]]]. induction t; [exact R0|].
  destruct (reg t) eqn:E; [|apply (Nr t E)].
  destruct (Rg t E) as [Gt [s [_ [E1 _]]]]. destruct (ex_sub (S t)) as [_ [A1 A2]].
  assert (E2 : sub (K (xh (S t))) b =
    add (smul (1 - s) (sub (K (xh t)) b)) (smul s (add (y t) (gradD K b xm (y t))))).
  { rewrite E1. unfold segment. rewrite (proj1 Klin), !(proj2 Klin). unfold gradD. apply vext. ips. ring. }
  rewrite E2. apply A1; apply A2; [apply Mo, IHt|]. apply A1; [apply Mo, Du|exact Gt].
Qed.

Lemma ex_orth : forall t u, Sp t u -> ip (gr (y t)) u = 0.
Proof.
  intros t u Hu. destruct (ex_sub t) as [_ [A1 A2]].
  destruct Alg as [_ [_ [_ [_ [Du _]]]]]. destruct (Du t) as [Y1 Y2].
  apply (line_min fd gr B Blin upp). intro s. unfold fd, fD. apply Ropp_le_contravar, Y2.
  apply A1; [exact Y1|]. apply A2, Hu.
Qed.

(* the inequality behind Lemma step (a), before the line search *)
Lemma ex_segment : forall t th, 0 <= th <= 1 ->
  FF (segment (xh t) (xm (y t)) th) - DD (y t) <= (1 - th) * gp t + / 2 * (th * th) * G gr y t.
Proof.
  intros t th Hth. set (x := segment (xh t) (xm (y t)) th).
  assert (Cx := ex_dom t). destruct (Hxm (y t)) as [Cp _].
  destruct (Sc0 _ _ th Cx Cp Hth) as [_ S1]. fold (segment (xh t) (xm (y t)) th) in S1. fold x in S1.
  assert (Q := gap_formula r K Ks b xm Kadj x (y t)).
  assert (Q0 := gap_formula r K Ks b xm Kadj (xh t) (y t)).
  set (a := sub (sub (K (xh t)) b) (y t)) in *.
  assert (E : sub (sub (K x) b) (y t) = add (smul (1 - th) a) (smul (- th) (gr (y t)))).
  { unfold x, segment, a, gr, gfD, gradD. rewrite (proj1 Klin), !(proj2 Klin). apply vext. ips. ring. }
  assert (O : ip (gr (y t)) a = 0).
  { unfold a. unfold sub at 1. rewrite ip_add_r, ip_smul_r.
    rewrite (ex_orth t _ (ex_res t)), (ex_orth t (y t)) by apply Alg. ring. }
  assert (E2 : ip (sub (sub (K x) b) (y t)) (sub (sub (K x) b) (y t)) =
     (1 - th) * (1 - th) * ip a a + th * th * G gr y t).
  { rewrite E. unfold G, g. ips. rewrite (ip_sym _ a (gr (y t))), O. ring. }
  rewrite E2 in Q.
  assert (E3 : ip (Ks (y t)) x = (1 - th) * ip (Ks (y t)) (xh t) + th * ip (Ks (y t)) (xm (y t))).
  { unfold x, segment. ips. ring. }
  rewrite E3 in Q. assert (N := ip_pos _ a).
  assert (N2 : (1 - th) * (1 - th) * ip a a <= (1 - th) * ip a a).
  { apply Rmult_le_compat_r; [exact N|]. clear - Hth. nra. }
  unfold gp, gap, FF, DD in *.
  assert (F r K b (xh t) = D r Ks b xm (y t) + / 2 * ip a a
     + (r (xh t) + ip (Ks (y t)) (xh t) - (r (xm (y t)) + ip (Ks (y t)) (xm (y t))))) as -> by lra.
  lra.
Qed.

Lemma ex_F : forall t s, (t <= s)%nat -> FF (xh s) <= FF (xh t).
Proof.
  intros t s L. induction L as [|s L IH]; [lra|]. apply Rle_trans with (2 := IH).
  destruct Alg as [_ [_ [_ [_ [_ [Rg Nr]]]]]]. destruct (reg s) eqn:E; [|apply (Nr s E)].
  destruct (Rg s E) as [_ [q [_ [_ M]]]]. assert (Q := M 0 ltac:(lra)).
  replace (segment (xh s) (xm (y s)) 0) with (xh s) in Q by (unfold segment; apply vext; ips; ring). exact Q.
Qed.

Lemma ex_D : forall t s, (t <= s)%nat -> DD (y t) <= DD (y s).
Proof.
  intros t s L. destruct Alg as [_ [_ [_ [_ [Du _]]]]]. apply (Du s). apply (ex_mono t s _ L), Du.
Qed.

Lemma ex_gap : forall t s, (t <= s)%nat -> gp s <= gp t.
Proof. intros t s L. assert (A1 := ex_F t s L). assert (A2 := ex_D t s L). unfold gp, gap. fold FF DD. lra. Qed.

(* ------------------------------------------------------------------ *)
(* The regular iterations before N, then N, then the maximizer of D    *)
(* ------------------------------------------------------------------ *)
Variables (ystar : H) (N : nat) (tt : nat -> nat).
Hypothesis Hs : forall u, DD u <= DD ystar.
Let M := count reg N.
Hypothesis I1 : forall i, (i < M)%nat -> (tt i < N)%nat /\ reg (tt i) = true.
Hypothesis I2 : forall i j, (i < j)%nat -> (j < M)%nat -> (tt i < tt j)%nat.

Definition T (i : nat) : nat := if (i <? M)%nat then tt i else N.
Definition yy (i : nat) : H := if (i <=? M)%nat then y (T i) else ystar.
Definition gam (i : nat) : R := if (i <=? M)%nat then gp (T i) else 0.

Lemma T_lt : forall i, (i < M)%nat -> (T i < N)%nat /\ reg (T i) = true.
Proof. intros i L. unfold T. destruct (Nat.ltb_spec i M); [apply I1, L|lia]. Qed.
Lemma T_M : T M = N.
Proof. unfold T. rewrite Nat.ltb_irrefl. reflexivity. Qed.
Lemma T_inc : forall i j, (i < j)%nat -> (j <= M)%nat -> (S (T i) <= T j)%nat.
Proof.
  intros i j L1 L2. destruct (Nat.eq_dec j M) as [->|Ne].
  - rewrite T_M. apply T_lt. lia.
  - unfold T. destruct (Nat.ltb_spec i M); [|lia]. destruct (Nat.ltb_spec j M); [|lia]. apply I2; lia.
Qed.
Lemma yy_in : forall i, (i <= M)%nat -> yy i = y (T i).
Proof. intros i L. unfold yy. destruct (Nat.leb_spec i M); [reflexivity|lia]. Qed.
Lemma yy_out : forall i, (M < i)%nat -> yy i = ystar.
Proof. intros i L. unfold yy. destruct (Nat.leb_spec i M); [lia|reflexivity]. Qed.
Lemma gam_in : forall i, (i <= M)%nat -> gam i = gp (T i).
Proof. intros i L. unfold gam. destruct (Nat.leb_spec i M); [reflexivity|lia]. Qed.
Lemma gam_out : forall i, (M < i)%nat -> gam i = 0.
Proof. intros i L. unfold gam. destruct (Nat.leb_spec i M); [lia|reflexivity]. Qed.

Lemma star_min : forall u, fd ystar <= fd u.
Proof. intro u. unfold fd, fD. apply Ropp_le_contravar, Hs. Qed.
Lemma star_grad : forall h, ip (gr ystar) h = 0.
Proof. intro h. apply (line_min fd gr B Blin upp). intro s. apply star_min. Qed.

Lemma yy_gg : forall t j, (j < t)%nat -> ip (gr (yy t)) (gr (yy j)) = 0.
Proof.
  intros t j L. destruct (le_lt_dec t M) as [Lt|Lt]; [|rewrite (yy_out t Lt); apply star_grad].
  rewrite !yy_in by lia. unfold gr at 2, gfD. rewrite ip_smul_r, (ex_orth (T t)); [ring|].
  apply (ex_mono (S (T j)) (T t)); [apply T_inc; assumption|].
  destruct Alg as [_ [_ [_ [_ [_ [Rg _]]]]]]. apply Rg, T_lt. lia.
Qed.

Lemma yy_y : forall t j, (j <= t)%nat -> ip (gr (yy t)) (yy j) = 0.
Proof.
  intros t j L. destruct (le_lt_dec t M) as [Lt|Lt]; [|rewrite (yy_out t Lt); apply star_grad].
  rewrite !yy_in by lia. apply ex_orth. destruct (Nat.eq_dec j t) as [->|Ne]; [apply Alg|].
  apply (ex_mono (T j) (T t)); [|apply Alg]. assert (Q := T_inc j t ltac:(lia) Lt). lia.
Qed.

Lemma yy_start : forall z0, Sp 0%nat z0 -> forall t, ip (gr (yy t)) z0 = 0.
Proof.
  intros z0 Hz t. destruct (le_lt_dec t M) as [Lt|Lt]; [|rewrite (yy_out t Lt); apply star_grad].
  rewrite yy_in by lia. apply ex_orth, (ex_mono 0 (T t)); [lia|exact Hz].
Qed.

Lemma gp_pos : forall t, 0 <= gp t.
Proof.
  intro t. assert (Q := weak_duality C r K Ks b xm Kadj Hxm (xh t) (y t) (ex_dom t)). unfold gp, gap. lra.
Qed.
Lemma gam_pos : forall t, 0 <= gam t.
Proof. intro t. unfold gam. destruct (t <=? M)%nat; [apply gp_pos|lra]. Qed.

Lemma gam_step : forall t th, 0 <= th <= 1 ->
  gam (S t) <= (1 - th) * gam t + / 2 * (th * th) * G gr yy t - (fd (yy t) - fd (yy (S t))).
Proof.
  intros t th Hth. destruct (lt_eq_lt_dec t M) as [[Lt|Lt]|Lt].
  - (* two regular iterations, or the last one and N *)
    rewrite !gam_in by lia. unfold G, g. rewrite !yy_in by lia. fold (g gr y (T t)). fold (G gr y (T t)).
    destruct (T_lt t Lt) as [_ Rt]. destruct Alg as [_ [_ [_ [_ [_ [Rg _]]]]]].
    destruct (Rg _ Rt) as [_ [s [_ [_ Mi]]]]. specialize (Mi th Hth).
    assert (Q1 := ex_segment (T t) th Hth). assert (Q2 := ex_F _ _ (T_inc t (S t) ltac:(lia) Lt)).
    unfold gp at 1, gap, fd, fD. unfold FF, DD in *. lra.
  - (* from N to the maximizer: weak duality *)
    subst t. rewrite gam_out, gam_in by lia. unfold G, g. rewrite yy_in, yy_out by lia.
    fold (g gr y (T M)). fold (G gr y (T M)).
    assert (Q1 := ex_segment (T M) th Hth).
    destruct (Sc0 _ _ th (ex_dom (T M)) (proj1 (Hxm (y (T M)))) Hth) as [Cs _].
    assert (Q2 := weak_duality C r K Ks b xm Kadj Hxm _ ystar Cs).
    fold (segment (xh (T M)) (xm (y (T M))) th) in Q2. unfold fd, fD. unfold FF, DD in *. lra.
  - rewrite !gam_out by lia. unfold G, g. rewrite !yy_out by lia. rewrite star_grad. lra.
Qed.

Lemma gam_potential : potential fd gr yy (fun t x => gam t <= x).
Proof.
  split; [|split].
  - intros t x th Hth Hw. apply Rle_trans with (1 := gam_step t th Hth).
    assert ((1 - th) * gam t <= (1 - th) * x) by (apply Rmult_le_compat_l; lra). lra.
  - intros; lra.
  - intros t x Hw. assert (Q := gam_pos t). lra.
Qed.

Variables (e : nat -> H) (lam : nat -> R) (k : nat) (P : R).
Hypothesis HP : 1 <= P.
Hypothesis Bsym : symmetric B.
Hypothesis Hout : outliers (fun u => add u (B u)) e lam k P.

Lemma ex_final :
  gp N <= gp 0%nat * Ek lam P k M /\
  (forall z0, Sp 0%nat z0 ->
     DD ystar - DD (y N) <= (DD ystar - DD (y 0%nat) + / 2 * ip (sub ystar z0) (sub ystar z0)) * Ek lam P k M) /\
  DD ystar - DD (y N) <= 2 * (DD ystar - DD (y 0%nat)) * Ek lam P k M /\
  ((2 * k < M)%nat -> gp N <=
     2 * (INR k + 1) * P * (DD ystar - DD (y 0%nat)) * exp (- (INR M - 2 * INR k - 5 / 2) / Theta P)).
Proof.
  destruct Hout as [He [Eig Ho0]].
  assert (Ho : forall u, (forall i, (i < k)%nat -> ip (e i) u = 0) -> ip u (B u) <= (P - 1) * ip u u).
  { intros u Hu. assert (Q := Ho0 u Hu). cbv beta in Q. rewrite ip_add_r in Q. lra. }
  assert (Il : linear (fun u => add u (B u))).
  { destruct Blin as [L1 L2]. split; intros; [rewrite L1|rewrite L2]; apply vext; ips; ring. }
  assert (Is : symmetric (fun u => add u (B u))) by (intros u w; ips; rewrite Bsym; ring).
  assert (Fq := form_of_eigen H _ e lam k P Il Is He (fun i Hi => proj1 (Eig i Hi)) Ho0).
  assert (Hf : forall u, ip u u + ip u (B u) <=
     P * ip u u + rsum (fun i => (lam i - P) * (ip (e i) u * ip (e i) u)) k).
  { intro u. specialize (Fq u). cbv beta in Fq. rewrite ip_add_r in Fq. exact Fq. }
  assert (SR := fun W x PW W0 => second_rate fd gr B Blin low upp e lam k P HP He
     (fun i Hi => proj2 (Eig i Hi)) Hf yy yy_y (v gr yy) 0 (v_orth gr yy yy_gg) (fun t => eq_refl) W PW M x W0).
  assert (E0 := Ek_pos lam P k M).
  assert (Y0 : DD (y 0%nat) <= DD (yy 0%nat)) by (rewrite yy_in by lia; apply ex_D; lia).
  assert (YN : yy M = y N) by (rewrite yy_in, T_M by lia; reflexivity).
  split.
  { assert (G0 : gam 0%nat <= gp 0%nat) by (rewrite gam_in by lia; apply ex_gap; lia).
    apply Rle_trans with (gam 0%nat * Ek lam P k M); [|apply Rmult_le_compat_r; lra].
    replace (gp N) with (gam M) by (rewrite gam_in, T_M by lia; reflexivity).
    apply le_min.
    - apply (process_rate fd gr B Blin low upp e k P HP He Ho yy yy_gg yy_y gam gam_pos).
      intros t th Hth _. apply (gam_step t th Hth).
    - exact (SR _ (gam 0%nat) gam_potential (Rle_refl _)). }
  assert (I : forall z0, Sp 0%nat z0 ->
     DD ystar - DD (y N) <= (DD ystar - DD (y 0%nat) + / 2 * ip (sub ystar z0) (sub ystar z0)) * Ek lam P k M).
  { intros z0 Hz. apply Rle_trans with
      ((DD ystar - DD (yy 0%nat) + / 2 * ip (sub ystar z0) (sub ystar z0)) * Ek lam P k M);
      [|apply Rmult_le_compat_r; lra].
    apply le_min.
    - assert (Q := process_min fd gr B Blin low upp e k P HP He Ho yy yy_gg yy_y ystar z0
        star_min (yy_start z0 Hz) M).
      rewrite YN in Q. unfold fd, fD in Q. fold DD in Q.
      replace (DD ystar - DD (y N)) with (- DD (y N) - - DD ystar) by ring.
      replace (DD ystar - DD (yy 0%nat)) with (- DD (yy 0%nat) - - DD ystar) by ring. exact Q.
    - assert (Q := potential_transfer fd gr low yy yy_gg yy_y ystar z0 star_min (yy_start z0 Hz) M _ SR).
      rewrite YN in Q. unfold fd, fD in Q. fold DD in Q.
      replace (DD ystar - DD (y N)) with (- DD (y N) - - DD ystar) by ring.
      replace (DD ystar - DD (yy 0%nat)) with (- DD (yy 0%nat) - - DD ystar) by ring. exact Q. }
  split; [exact I|].
  assert (DS := dual_start C r K Ks b xm Kadj Hxm y B Blin upp ystar Hs). fold DD in DS.
  split.
  { apply Rle_trans with (1 := I (y 0%nat) (proj1 (proj1 (proj2 (proj2 (proj2 (proj2 Alg)))) 0%nat))).
    apply Rmult_le_compat_r; lra. }
  intro HM. assert (Q := process_free fd gr B Blin low upp e k P HP He Ho yy yy_gg yy_y gam ystar gam_pos gam_step
    star_min M HM).
  rewrite gam_in, T_M in Q by lia. apply Rle_trans with (1 := Q).
  apply Rmult_le_compat_r; [apply Rlt_le, exp_pos|]. assert (K0 := pos_INR k).
  apply Rmult_le_compat_l; [nra|]. unfold fd, fD. fold DD. lra.
Qed.
End Extra.

(* Conclusion of Corollary extra; g N is g_{N+1} of the paper *)
Definition extra_conclusion {X H : IPS} (C : X -> Prop) (r : X -> R) (K : X -> H) (Ks : H -> X) (b : H)
    (xm : H -> X) (xh : nat -> X) (y : nat -> H) (Sp : nat -> H -> Prop) (lam : nat -> R) (k : nat) (P : R)
    (M N : nat) : Prop :=
  let E := Ek lam P k M in
  let g := gap r K Ks b xm xh y in
  let Dd := D r Ks b xm in
  (* g bounds the error *)
  (forall x, C x -> F r K b (xh N) - F r K b x <= g N) /\
  (* (rate) *)
  g N <= g 0%nat * E /\
  (* (ratedual) *)
  forall ystar, (forall u, Dd u <= Dd ystar) ->
    (forall z0, Sp 0%nat z0 ->
       Dd ystar - Dd (y N) <= (Dd ystar - Dd (y 0%nat) + / 2 * ip (sub ystar z0) (sub ystar z0)) * E) /\
    Dd ystar - Dd (y N) <= 2 * (Dd ystar - Dd (y 0%nat)) * E /\
    (* (ratefree) *)
    ((2 * k < M)%nat -> g N <=
       2 * (INR k + 1) * P * (Dd ystar - Dd (y 0%nat)) * exp (- (INR M - 2 * INR k - 5 / 2) / Theta P)) /\
    (* (relgap) *)
    (forall x eps, C x -> 0 < eps <= 1 ->
       INR M >= 2 * INR k + 5 / 2 + (sqrt (P / 2) + 1 / 2) * ln (2 * (INR k + 1) * P / eps) ->
       g N <= eps * (F r K b x - r (xm zero))).

Lemma extra_upp :
  forall (X H : IPS) (C : X -> Prop) (r : X -> R) (K : X -> H) (Ks : H -> X) (b : H)
         (xm : H -> X) (reg : nat -> bool) (xh : nat -> X) (y : nat -> H) (Sp : nat -> H -> Prop) (B : H -> H)
         (e : nat -> H) (lam : nat -> R) (k : nat) (P : R),
  linop K -> adjoint K Ks -> strongly_convex_on C r 0 ->
  model_minimizer C r Ks xm -> extended C r K Ks b xm reg xh y Sp ->
  linear B -> symmetric B -> upper_bound (fD r Ks b xm) (gfD K b xm) B ->
  1 <= P -> outliers (fun u => add u (B u)) e lam k P ->
  (exists ystar, forall u, D r Ks b xm u <= D r Ks b xm ystar) ->
  forall N, extra_conclusion C r K Ks b xm xh y Sp lam k P (count reg N) N.
Proof.
  intros X H C r K Ks b xm reg xh y Sp B e lam k P Kl Ka Sc0 Hx Al Bl Bs upp HP Ho [y0 Hy0] N.
  destruct (enumeration reg N) as [tt [I1 I2]].
  assert (Fi := fun ystar Hs => ex_final C r K Ks b xm Kl Ka Hx Sc0 B Bl upp reg xh y Sp Al ystar N tt Hs I1 I2
    e lam k P HP Bs Ho).
  unfold extra_conclusion. split; [|split].
  - intros x Cx. assert (Q := weak_duality C r K Ks b xm Ka Hx x (y N) Cx). unfold gap. lra.
  - apply (Fi y0 Hy0).
  - intros ystar Hs. destruct (Fi ystar Hs) as [_ [Q1 [Q2 Q3]]].
    split; [exact Q1|]. split; [exact Q2|]. split; [exact Q3|].
    intros x eps Cx He0 HM.
    refine (relative_scalar P _ _ _ k (count reg N) eps HP _ He0 HM Q3). split.
    + specialize (Hs (y 0%nat)). lra.
    + assert (W := weak_duality C r K Ks b xm Ka Hx x ystar Cx).
      destruct Al as [_ [_ [Su [_ [Mx _]]]]].
      assert (W0 := proj2 (Mx 0%nat) zero (proj1 (Su 0%nat))).
      assert (E : D r Ks b xm zero = r (xm zero)).
      { unfold D. rewrite (ip_sym _ (Ks zero)), <- Ka. ips. ring. }
      lra.
Qed.

(* Corollary extra under assumption (A) *)
Theorem extra_A :
  forall (X H : IPS) (C : X -> Prop) (r : X -> R) (K : X -> H) (Ks : H -> X) (b : H)
         (xm : H -> X) (reg : nat -> bool) (xh : nat -> X) (y : nat -> H) (Sp : nat -> H -> Prop) (gpsi B : H -> H)
         (e : nat -> H) (lam : nat -> R) (k : nat) (P : R),
  linop K -> adjoint K Ks -> strongly_convex_on C r 0 ->
  model_minimizer C r Ks xm ->
  has_gradient (psi_dual r Ks xm) gpsi ->
  linear B -> symmetric B ->
  convex (fun u => / 2 * ip u (B u) - psi_dual r Ks xm u) ->
  extended C r K Ks b xm reg xh y Sp ->
  1 <= P -> outliers (fun u => add u (B u)) e lam k P ->
  (exists ystar, forall u, D r Ks b xm u <= D r Ks b xm ystar) ->
  forall N, extra_conclusion C r K Ks b xm xh y Sp lam k P (count reg N) N.
Proof.
  intros X H C r K Ks b xm reg xh y Sp gpsi B e lam k P Kl Ka Sc0 Hx Dp Bl Bs HA Al HP Ho Ex.
  exact (extra_upp X H C r K Ks b xm reg xh y Sp B e lam k P Kl Ka Sc0 Hx Al Bl Bs
    (upper_of_A C r K Ks b xm Ka Hx gpsi B Dp Bl Bs HA) HP Ho Ex).
Qed.

(* Corollary extra for mu-strongly convex r, A = I + (1/mu) K K^* *)
Theorem extra_strongly_convex :
  forall (X H : IPS) (C : X -> Prop) (r : X -> R) (K : X -> H) (Ks : H -> X) (b : H)
         (xm : H -> X) (mu : R) (reg : nat -> bool) (xh : nat -> X) (y : nat -> H) (Sp : nat -> H -> Prop)
         (e : nat -> H) (lam : nat -> R) (k : nat) (P : R),
  linop K -> adjoint K Ks ->
  0 < mu -> strongly_convex_on C r mu ->
  model_minimizer C r Ks xm ->
  extended C r K Ks b xm reg xh y Sp ->
  1 <= P -> outliers (fun u => add u (smul (/ mu) (K (Ks u)))) e lam k P ->
  (exists ystar, forall u, D r Ks b xm u <= D r Ks b xm ystar) ->
  forall N, extra_conclusion C r K Ks b xm xh y Sp lam k P (count reg N) N.
Proof.
  intros X H C r K Ks b xm mu reg xh y Sp e lam k P Kl Ka Hmu Sc Hx Al HP Ho Ex.
  apply (extra_upp X H C r K Ks b xm reg xh y Sp (fun u => smul (/ mu) (K (Ks u))) e lam k P Kl Ka
    (sc_weaken X C r mu (Rlt_le _ _ Hmu) Sc) Hx Al).
  - apply B_linear; assumption.
  - intros u w. rewrite ip_smul, ip_smul_r, Ka. f_equal. rewrite (ip_sym _ u (K (Ks w))), Ka. apply ip_sym.
  - eapply fD_upper; eauto.
  - exact HP.
  - exact Ho.
  - exact Ex.
Qed.

(* every second iteration is regular: 2N iterations contain N regular ones *)
Lemma half_regular : forall N, count Nat.even (2 * N) = N.
Proof.
  induction N as [|N IH]; [reflexivity|]. replace (2 * S N)%nat with (S (S (2 * N))) by lia.
  cbn [count]. rewrite IH, Nat.even_succ, Nat.odd_mul, Nat.even_mul. simpl. lia.
Qed.

(* Algorithm 1 itself is the case in which all iterations are regular *)
Lemma algorithm_extended :
  forall (X H : IPS) (C : X -> Prop) (r : X -> R) (K : X -> H) (Ks : H -> X) (b : H)
         (xm : H -> X) (xh : nat -> X) (y : nat -> H),
  algorithm C r K Ks b xm xh y ->
  extended C r K Ks b xm (fun _ => true) xh y (fun t => span (gens K b xm xh y) (S t)).
Proof.
  intros X H C r K Ks b xm xh y [C0 [Du Pr]]. split; [exact C0|]. split; [apply (span_last (gens K b xm xh y) 0)|].
  split; [intro t; split; [apply span_zero|split; [intros; apply span_add; assumption|intros; apply span_smul; assumption]]|].
  split; [intros; apply span_S; assumption|]. split; [exact Du|]. split.
  - intros t _. split; [apply (span_last (gens K b xm xh y) (S t))|apply Pr].
  - intros t E. discriminate E.
Qed.
Lemma count_all : forall N, count (fun _ => true) N = N.
Proof. induction N; simpl; lia. Qed.

(* Proposition proxstep. m is the model, eta >= e_t^2 is the hypothesis that F <= m + eta/2 |x - xh|^2,
   p minimizes m + eta/2 |x - xh|^2 *)
Theorem proximal_step : forall (X : IPS) (C : X -> Prop) (Fu m : X -> R) (mu eta : R) (xh p xs : X),
  0 < mu -> 0 <= eta -> strongly_convex_on C Fu mu -> C xh -> C xs -> C p ->
  (forall x, C x -> m x <= Fu x /\ Fu x <= m x + eta / 2 * ip (sub x xh) (sub x xh)) ->
  (forall x, C x -> m p + eta / 2 * ip (sub p xh) (sub p xh) <= m x + eta / 2 * ip (sub x xh) (sub x xh)) ->
  Fu p - Fu xs <= eta / (mu + eta) * (Fu xh - Fu xs).
Proof.
  intros X C Fu m mu eta xh p xs Hmu Heta Sc Ch Cs Cp Md Mi. set (tau := mu / (mu + eta)).
  assert (T1 : tau * (mu + eta) = mu) by (unfold tau; field; lra).
  assert (T2 : eta / (mu + eta) = 1 - tau) by (unfold tau; field; lra).
  assert (T3 : 0 <= tau <= 1).
  { split; [unfold tau; apply Rmult_le_pos; [lra|apply Rlt_le, Rinv_0_lt_compat; lra]|].
    apply Rmult_le_reg_r with (mu + eta); lra. }
  destruct (Sc xh xs tau Ch Cs T3) as [Cx S1]. set (x := add (smul (1 - tau) xh) (smul tau xs)) in *.
  assert (E : ip (sub x xh) (sub x xh) = tau * tau * ip (sub xh xs) (sub xh xs)).
  { unfold x. ips. rewrite (ip_sym _ xs xh). ring. }
  assert (Q1 := proj2 (Md p Cp)). assert (Q2 := Mi x Cx). assert (Q3 := proj1 (Md x Cx)). rewrite E in Q2.
  set (d := ip (sub xh xs) (sub xh xs)) in *. rewrite T2.
  assert (Z : mu / 2 * (tau * (1 - tau)) * d = eta / 2 * (tau * tau * d)).
  { replace (mu * (1 - tau)) with (eta * tau) by lra || idtac.
    assert (Z1 : mu * (1 - tau) = eta * tau) by lra.
    replace (mu / 2 * (tau * (1 - tau)) * d) with (/ 2 * (mu * (1 - tau)) * tau * d) by field. rewrite Z1. field. }
  lra.
Qed.

Print Assumptions extra_A.
Print Assumptions extra_strongly_convex.
Print Assumptions proximal_step.
