(* ==================================================================
   Consistency check for Theorem mem: in R^2 all hypotheses of
   mem_strongly_convex hold for a run with a genuine reset, i.e. a reset
   that discards a direction.

   K = diag(2,1), b = (1,0), r(x) = |x|^2/2 + |x_2|, mu = 1, q = 1,
   start xh_1 = (1/2, 1). Eigenvalues of K K^T: 4, 1, so rho_1 = 1/4.
   S_1 = span (0,1), y_1 = 0, x(y_1) = 0, grad D(y_1) = (-1,0), xh_2 = 0.
   Sbar = R^2 has the leading Ritz vector (1,0), and the reset gives
   S_2 = span (1,0); the direction (0,1) is lost.
   Then y_2 = (-1/5,0) and xh_3 = (2/5,0) are optimal.

   For Corollary seq: the same problem is solved again and again with full
   memory. The first problem takes two iterations, the others, which start
   with the recycled space, one iteration.
   ================================================================== *)
Require Import Reals Lra Lia Psatz.
Require Import Outliers Gap Spectrum Memory Recycling Instances.
Open Scope R_scope.

Definition R2 : IPS := prod_IPS R_IPS R_IPS.
Definition mk (a b : R) : R2 := ((a, b) : (R * R)%type).

Definition K3 : R2 -> R2 := fun x => mk (2 * fst x) (snd x).
Definition b3 : R2 := mk 1 0.
Definition C3 : R2 -> Prop := fun _ => True.
Definition r3 : R2 -> R := fun x => / 2 * (fst x * fst x + snd x * snd x) + Rabs (snd x).
Definition soft (s : R) : R := if Rle_dec s (-1) then - s - 1 else if Rle_dec 1 s then 1 - s else 0.
Definition xm3 : R2 -> R2 := fun y => mk (- (2 * fst y)) (soft (snd y)).
Definition xh3 (t : nat) : R2 := match t with O => mk (/ 2) 1 | S O => mk 0 0 | _ => mk (2 / 5) 0 end.
Definition y3 (t : nat) : R2 := match t with O => mk 0 0 | _ => mk (- / 5) 0 end.
Definition Sp3 (t : nat) : R2 -> Prop :=
  match t with O => span (fun _ => sub (K3 (xh3 0)) b3) 1 | _ => fun u => snd u = 0 end.
Definition e3 (i : nat) : R2 := match i with O => mk 1 0 | _ => mk 0 1 end.
Definition lam3 (i : nat) : R := match i with O => 4 | _ => 1 end.

Lemma mk_eq : forall (u : R2) a b, fst u = a -> snd u = b -> u = mk a b.
Proof. intros [u1 u2] a b Ha Hb. simpl in *. subst. reflexivity. Qed.

Lemma soft_min : forall s x : R, / 2 * (soft s * soft s) + Rabs (soft s) + s * soft s <= / 2 * (x * x) + Rabs x + s * x.
Proof.
  intros s x. unfold soft.
  assert (Z1 := Rle_0_sqr (x + s + 1)). assert (Z2 := Rle_0_sqr (x + s - 1)). assert (Z3 := Rle_0_sqr x).
  unfold Rsqr in *.
  destruct (Rle_dec s (-1)) as [L|L]; [|destruct (Rle_dec 1 s) as [L'|L']].
  - rewrite (Rabs_right (- s - 1)) by lra. assert (A := Rle_abs x). lra.
  - rewrite (Rabs_left1 (1 - s)) by lra. assert (A := Rle_abs (- x)). rewrite Rabs_Ropp in A. lra.
  - rewrite Rabs_R0. unfold Rabs. destruct (Rcase_abs x) as [A|A].
    + assert (0 <= (- x) * (1 - s)) by (apply Rmult_le_pos; lra). lra.
    + assert (0 <= x * (1 + s)) by (apply Rmult_le_pos; lra). lra.
Qed.

Lemma soft_0 : soft 0 = 0.
Proof. unfold soft. destruct (Rle_dec 0 (-1)); [lra|]. destruct (Rle_dec 1 0); lra. Qed.

Lemma lin3 : linop K3.
Proof. split; intros; unfold K3; simpl; apply mk_eq; simpl; ring. Qed.
Lemma adj3 : adjoint K3 K3.
Proof. intros u w. unfold K3. simpl. ring. Qed.

Lemma sc3 : strongly_convex_on C3 r3 1.
Proof.
  intros [u1 u2] [v1 v2] s _ _ Hs. split; [exact I|]. unfold r3, sub. simpl.
  assert (A : Rabs (s * u2 + (1 - s) * v2) <= s * Rabs u2 + (1 - s) * Rabs v2 /\
              Rabs ((1 - s) * u2 + s * v2) <= (1 - s) * Rabs u2 + s * Rabs v2).
  { split; (eapply Rle_trans; [apply Rabs_triang|]); rewrite !Rabs_mult, (Rabs_right s), (Rabs_right (1 - s)) by lra; lra. }
  destruct A as [A1 A2]. first [lra | nra].
Qed.

Lemma mm3 : model_minimizer C3 r3 K3 xm3.
Proof.
  intros [y1 y2']. split; [exact I|]. intros [x1 x2] _. unfold r3, xm3, K3. simpl.
  assert (S := soft_min y2' x2). assert (Z := Rle_0_sqr (x1 + 2 * y1)). unfold Rsqr in Z. lra.
Qed.

Lemma eig3 : leading_eigen (fun u => K3 (K3 u)) e3 lam3 1.
Proof.
  split; [|split; [|split; [|split; [|split]]]].
  - intros i j Hi Hj D. lia.
  - intros i Hi. left. destruct i; [|lia]. simpl. ring.
  - intros i Hi. destruct i; [|lia]. unfold K3. simpl. apply mk_eq; simpl; ring.
  - intros i j Hi Hj. unfold lam3. destruct i, j; try lra; lia.
  - simpl. lra.
  - intros [u1 u2] Hu. specialize (Hu 0%nat ltac:(lia)). unfold K3. simpl in *.
    assert (u1 = 0) by lra. subst. lra.
Qed.

(* value of the model minimizer and of the dual function on the line S_2 *)
Lemma D3_formula : forall y : R2, D r3 K3 b3 xm3 y =
  - / 2 * (fst y * fst y + snd y * snd y) - fst y - 2 * (fst y * fst y)
  + (/ 2 * (soft (snd y) * soft (snd y)) + Rabs (soft (snd y)) + snd y * soft (snd y)).
Proof. intros [y1 y2']. unfold D, r3, xm3, K3, b3. simpl. field. Qed.

Lemma grad0 : gradD K3 b3 xm3 (y3 0) = mk (-1) 0.
Proof. unfold gradD, xm3, K3, b3, y3, sub. simpl. rewrite soft_0. apply mk_eq; simpl; ring. Qed.
Lemma grad1 : forall t, gradD K3 b3 xm3 (y3 (S t)) = mk 0 0.
Proof. intro. unfold gradD, xm3, K3, b3, y3, sub. simpl. rewrite soft_0. apply mk_eq; simpl; field. Qed.

Lemma Sbar0_all : forall u : R2, Splus (Sp3 0) (gradD K3 b3 xm3 (y3 0)) u.
Proof.
  intros [u1 u2]. rewrite grad0. exists (mk 0 u2), (- u1). split.
  - exists (fun _ => u2). unfold K3, b3, xh3, sub. simpl. symmetry. apply mk_eq; simpl; field.
  - simpl. symmetry. apply mk_eq; simpl; ring.
Qed.

Lemma ritz3 : leading_ritz (fun u => K3 (K3 u)) (Splus (Sp3 0) (gradD K3 b3 xm3 (y3 0))) 1 e3 1.
Proof.
  exists 2%nat, lam3. split; [reflexivity|]. split; [|split; [|split]].
  - intros i j Hi Hj. destruct i as [|[|]], j as [|[|]]; try lia; simpl; ring.
  - intros [u1 u2]. split; [|intros _; apply Sbar0_all]. intros _.
    exists (fun i => match i with O => u1 | _ => u2 end). simpl. symmetry. apply mk_eq; simpl; ring.
  - intros i [w1 w2] Hi _. destruct i as [|[|]]; try lia; unfold K3, sub; simpl; ring.
  - intros i j Hi Hj. unfold lam3. destruct i, j; try lra; lia.
Qed.

Lemma alg3 : limited_memory C3 r3 K3 K3 b3 xm3 1 xh3 y3 Sp3.
Proof.
  split; [exact I|]. split; [intro u; reflexivity|]. split; [|split].
  - intros [|t]; split.
    + exists (fun _ => 0). simpl. symmetry. apply mk_eq; simpl; ring.
    + intros u [c ->]. rewrite !D3_formula. unfold y3, K3, b3, xh3, sub. simpl. rewrite soft_0, Rabs_R0.
      match goal with |- context [soft ?z] => set (s := z) end.
      assert (M := soft_min s 0). rewrite Rabs_R0 in M. assert (Z := Rle_0_sqr s). unfold Rsqr in Z.
      assert (E : 0 + c 0%nat * (2 * / 2 + -1 * 1) = 0) by field. rewrite ?E. lra.
    + reflexivity.
    + intros [u1 u2] Hu. simpl in Hu. subst u2. rewrite !D3_formula. unfold y3. simpl. rewrite soft_0, Rabs_R0.
      assert (Z := Rle_0_sqr (5 * u1 + 1)). unfold Rsqr in Z. lra.
  - intros [|[|t]]; exists 1; (split; [lra|]); (split;
      [unfold xh3, y3, xm3, segment; simpl; rewrite soft_0; symmetry; apply mk_eq; simpl; field|]);
      intros s Hs; unfold F, segment, K3, r3, sub, b3, xm3, y3, xh3; simpl; rewrite ?soft_0.
    + rewrite Rabs_R0, Rabs_right by lra. nra.
    + rewrite !Rabs_right by lra. nra.
    + rewrite !Rabs_right by lra. nra.
  - intros [|t]; cbv zeta.
    + right. exists e3, 1%nat. split; [exact ritz3|]. intros [u1 u2]. rewrite grad0. split.
      * intro Hu. simpl in Hu. subst u2. exists (mk u1 0), 0, 0, 0. split.
        -- exists (fun _ => u1). simpl. symmetry. apply mk_eq; simpl; ring.
        -- unfold y3, K3, b3, xh3, sub. simpl. symmetry. apply mk_eq; simpl; ring.
      * intros [kp [c1 [c2 [c3 [[c ->] ->]]]]]. unfold y3, K3, b3, xh3, sub. simpl. ring.
    + left. intros [u1 u2]. rewrite grad1. split.
      * intro Hu. exists (mk u1 u2), 0. split; [exact Hu|]. simpl. symmetry. apply mk_eq; simpl; ring.
      * intros [[s1 s2] [c [Hs E]]]. simpl in Hs. subst s2. rewrite E. simpl. ring.
Qed.

(* the reset discards a direction *)
Lemma reset_is_genuine : exists u, Splus (Sp3 0) (gradD K3 b3 xm3 (y3 0)) u /\ ~ Sp3 1 u.
Proof. exists (mk 0 1). split; [apply Sbar0_all|]. simpl. lra. Qed.

(* the bound for k = q = 1: rho_1 = 1/4, P_1 = 2 *)
Example mem_applies : forall N,
  gap r3 K3 K3 b3 xm3 xh3 y3 N <= gap r3 K3 K3 b3 xm3 xh3 y3 0 *
    exp (- ((1 - 2 * (1 / 4)) * INR N - 2 * INR 1 - / 2) / Theta (1 + 1 / 1)).
Proof.
  intro N.
  assert (Q := mem_strongly_convex R2 R2 C3 r3 K3 K3 b3 xm3 1 1 xh3 y3 Sp3 e3 lam3 lin3 adj3 Rlt_0_1 sc3 mm3 alg3 eig3).
  destruct Q as [_ [Q _]]. apply (Q 1%nat (le_n 1)). simpl. lra.
Qed.

(* ------------------------------------------------------------------ *)
(* Corollary seq and Proposition warm                                   *)
(* ------------------------------------------------------------------ *)
Definition whole : R2 -> Prop := fun _ => True.
Definition xhs (i : nat) : nat -> R2 :=
  match i with O => xh3 | _ => fun t => match t with O => mk (/ 2) 1 | _ => mk (2 / 5) 0 end end.
Definition ys (i : nat) : nat -> R2 := match i with O => y3 | _ => fun _ => mk (- / 5) 0 end.
Definition Sps (i : nat) : nat -> R2 -> Prop :=
  match i with O => fun t => match t with O => Sp3 0 | _ => whole end | _ => fun _ => whole end.
Definition Its (i : nat) : nat := match i with O => 2%nat | _ => 1%nat end.

Lemma whole_fin : fin_dim whole e3 2.
Proof.
  intros [u1 u2]. split; [intros _|intros _; exact I].
  exists (fun i => match i with O => u1 | _ => u2 end). simpl. symmetry. apply mk_eq; simpl; ring.
Qed.

Lemma D3_max : forall u, D r3 K3 b3 xm3 u <= D r3 K3 b3 xm3 (mk (- / 5) 0).
Proof.
  intros [u1 u2]. rewrite !D3_formula. simpl in *. rewrite soft_0, Rabs_R0.
  assert (M := soft_min u2 0). rewrite Rabs_R0 in M.
  assert (Z := Rle_0_sqr (5 * u1 + 1)). assert (Z2 := Rle_0_sqr u2). unfold Rsqr in *. lra.
Qed.

Lemma F3_min : forall x, F r3 K3 b3 (mk (2 / 5) 0) <= F r3 K3 b3 x.
Proof.
  intros [x1 x2]. unfold F, r3, K3, b3, sub. simpl. rewrite Rabs_R0.
  assert (Z := Rle_0_sqr (5 * x1 - 2)). assert (Z2 := Rle_0_sqr x2). assert (A := Rabs_pos x2).
  unfold Rsqr in *. lra.
Qed.

Lemma from3 : forall i, memory_from C3 r3 K3 K3 b3 xm3 (xhs i) (ys i) (Sps i).
Proof.
  destruct alg3 as [_ [S0 [Du [Pr _]]]].
  intros [|i]; (split; [exact I|]).
  - split; [exists (fun _ => sub (K3 (xh3 0)) b3), 1%nat; exact S0|]. split; [|split; [|split]].
    + apply S0. exact (span_last (fun _ => sub (K3 (xh3 0)) b3) 0).
    + intros [|t]; [apply (Du 0%nat)|]. split; [exact I|]. intros u _. apply D3_max.
    + exact Pr.
    + intros [|t] u.
      * split; [intros _; apply Sbar0_all|intros _; exact I].
      * split; [|intros _; exact I]. intros _. exists u, 0. split; [exact I|]. apply vext. ips. ring.
  - split; [exists e3, 2%nat; exact whole_fin|]. split; [exact I|]. split; [|split].
    + intro t. split; [exact I|]. intros u _. apply D3_max.
    + intro t. exists 1. split; [lra|].
      assert (E : xhs (S i) (S t) = mk (2 / 5) 0) by reflexivity. rewrite E. split; [|intros; apply F3_min].
      unfold ys, xm3, segment. simpl. rewrite soft_0. destruct t; simpl; symmetry; apply mk_eq; simpl; field.
    + intros t u. split; [|intros _; exact I]. intros _. exists u, 0. split; [exact I|]. apply vext. ips. ring.
Qed.

Example sequences_applies : forall M,
  rsum (fun i => Rmax 0 (INR (Its i) - 5 / 2)) M <= 2 * INR 1 +
  rsum (fun i => Theta (1 + 1 / 1) * Rmax 0 (ln (gap r3 K3 K3 b3 xm3 (xhs i) (ys i) 0 / (/ 4)))) M.
Proof.
  apply (sequences R2 R2 K3 K3 (fun _ => C3) (fun _ => r3) (fun _ => b3) (fun _ => xm3) (fun _ => 1) (fun _ => / 4)
    xhs ys Sps Its e3 1 1 lin3 adj3).
  - intro i. split; [lra|]. split; [lra|]. split; [exact sc3|exact mm3].
  - exact from3.
  - intros i u. split; [|intros _; exact I]. intros _. exists u, 0. split.
    + destruct i; exact I.
    + apply vext. ips. ring.
  - intros [|i] t Ht; [|discriminate]. injection Ht as <-. simpl. rewrite D3_formula. unfold F, r3, K3, b3, sub. simpl.
    rewrite soft_0, Rabs_R0. lra.
  - lra.
  - intros i j Hi Hj. destruct i, j; try lia. simpl. ring.
  - intros u Hu. exact (proj2 (proj2 (proj2 (proj2 (proj2 eig3)))) u Hu).
Qed.
