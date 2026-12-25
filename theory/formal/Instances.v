(* ==================================================================
   Consistency check: R^n is an instance of the inner product spaces used,
   and the hypotheses of the theorems hold for two small examples.
   ================================================================== *)
Require Import Reals Lra Lia Psatz.
Require Import Outliers Gap Additive Spectrum.
Open Scope R_scope.

(* The definitions are not vacuous: the real line and finite products are
   instances of IPS, so every R^n is one, and the hypotheses of the theorems
   hold for concrete data. *)

Definition R_IPS : IPS.
Proof.
  refine {| vec := R; zero := 0; add := Rplus; smul := Rmult; ip := Rmult |};
    intros; try ring; try nra.
Defined.

Definition prod_IPS (U V : IPS) : IPS.
Proof.
  refine {| vec := (U * V)%type; zero := (zero, zero);
    add := fun a b => (add (fst a) (fst b), add (snd a) (snd b));
    smul := fun c a => (smul c (fst a), smul c (snd a));
    ip := fun a b => ip (fst a) (fst b) + ip (snd a) (snd b) |};
    intros; simpl.
  - f_equal; apply add_comm.
  - f_equal; apply add_assoc.
  - destruct u; simpl; f_equal; apply add_zero.
  - f_equal; apply add_opp.
  - f_equal; apply smul_add.
  - f_equal; apply smul_plus.
  - f_equal; apply smul_mult.
  - destruct u; simpl; f_equal; apply smul_one.
  - rewrite (ip_sym _ (fst u)), (ip_sym _ (snd u)). ring.
  - rewrite !ip_add. ring.
  - rewrite !ip_smul. ring.
  - assert (A := ip_pos _ (fst u)). assert (B := ip_pos _ (snd u)). lra.
  - assert (A := ip_pos _ (fst u)). assert (B := ip_pos _ (snd u)). destruct u as [u1 u2]; simpl in *.
    rewrite (ip_def _ u1), (ip_def _ u2) by lra. reflexivity.
Defined.

Fixpoint Rn (n : nat) : IPS := match n with O => R_IPS | S m => prod_IPS (Rn m) R_IPS end.

(* f(x) = x^2/2 + x^2 (1/2) - 2 x on the line: Hessian 2, between 1 and A = 3,
   minimizer 1, k = 0, P = 3; y_0 = 0 and y_t = 1 for t >= 1 *)
Definition f1 : R_IPS -> R := fun x : R => x * x - 2 * x.
Definition g1 : R_IPS -> R_IPS := fun x : R => 2 * x - 2.
Definition A1 : R_IPS -> R_IPS := fun x : R => 3 * x.
Definition y1 : nat -> R_IPS := fun t => match t with O => 0 | S _ => 1 end.

Lemma f1_gradient : has_gradient f1 g1.
Proof.
  apply (bounds_gradient R_IPS f1 g1 (fun x : R => x)).
  - split; intros; reflexivity.
  - intros y z. unfold psi_of, f1, g1, sub. simpl. simpl in y, z.
    assert (Z := Rle_0_sqr (z - y)). unfold Rsqr in Z. lra.
  - intros y z. unfold psi_of, f1, g1, sub. simpl. simpl in y, z. lra.
Qed.

Lemma y1_method : subspace_method f1 g1 y1.
Proof.
  intros [|t]; split.
  - exists (fun _ => 0). reflexivity.
  - intros u [c ->]. simpl. lra.
  - apply span_mono with 1%nat; [lia|]. exists (fun _ => - / 2). unfold y1, g1. simpl. lra.
  - intros u _. unfold y1, f1. simpl in *.
    assert (Z := Rle_0_sqr (u - 1)). unfold Rsqr in Z. lra.
Qed.

Example corollary_gen_applies : forall N : nat,
  f1 (y1 N) - f1 (1 : R) <= 2 * (f1 (0 : R) - f1 (1 : R)) * exp (- (INR N - 2 * INR 0 - / 2) / Theta 3).
Proof.
  intro N. apply (corollary_gen R_IPS f1 g1 A1 (fun _ => 0) 0 3 y1 (1 : R)).
  - exact f1_gradient.
  - split; intros; unfold A1; simpl; ring.
  - intros u v. unfold A1. simpl. ring.
  - intro u. unfold A1. simpl. simpl in u.
    assert (Z := Rle_0_sqr u). unfold Rsqr in Z. lra.
  - intros u v s Hs. unfold f1. simpl. simpl in u, v.
    assert (0 <= s * (1 - s) * ((u - v) * (u - v))) by (apply Rmult_le_pos; [nra|apply Rle_0_sqr]). nra.
  - intros u v s Hs. unfold f1, A1. simpl. simpl in u, v.
    assert (0 <= s * (1 - s) * ((u - v) * (u - v))) by (apply Rmult_le_pos; [nra|apply Rle_0_sqr]). nra.
  - intros i j Hi. lia.
  - intros u _. unfold A1. simpl. simpl in u. lra.
  - lra.
  - exact y1_method.
  - intro u. unfold f1. simpl. simpl in u.
    assert (Z := Rle_0_sqr (u - 1)). unfold Rsqr in Z. lra.
Qed.

(* Composite problem on the line with a constraint:
   1/2 (x-1)^2 + r(x), r(x) = x^2/2 for x <= 1/4 and infinity otherwise,
   K = identity, b = 1, mu = 1, A = I + K K^* / mu = 2, k = 0, P = 2,
   start 0; the solution is 1/4, the dual solution -3/4. *)
Definition C2 : R_IPS -> Prop := fun x : R => x <= / 4.
Definition r2 : R_IPS -> R := fun x : R => x * x / 2.
Definition id2 : R_IPS -> R_IPS := fun x : R => x.
Definition xm2 : R_IPS -> R_IPS := fun y : R => Rmin (- y) (/ 4).
Definition xh2 : nat -> R_IPS := fun t => match t with O => 0 | S _ => / 4 end.
Definition y2 : nat -> R_IPS := fun _ => - (3 / 4).

Lemma sc2 : strongly_convex_on C2 r2 1.
Proof.
  intros u v s Cu Cv Hs. unfold C2, r2, sub in *. simpl in *. split; [nra|]. right. field.
Qed.

Lemma mm2 : model_minimizer C2 r2 id2 xm2.
Proof.
  intro y. unfold C2, r2, id2, xm2. simpl in *. split; [apply Rmin_r|]. intros x Cx.
  unfold Rmin. destruct (Rle_dec (- y) (/ 4)) as [L|L].
  - assert (Z := Rle_0_sqr (x + y)). unfold Rsqr in Z. lra.
  - assert (0 <= (/ 4 - x) * (- y - / 4)) by (apply Rmult_le_pos; lra).
    assert (Z := Rle_0_sqr (x - / 4)). unfold Rsqr in Z. lra.
Qed.

Lemma xm2_y2 : xm2 (- (3/4) : R) = / 4.
Proof. unfold xm2, Rmin. destruct (Rle_dec (- - (3/4)) (/4)); lra. Qed.

Lemma alg2 : algorithm C2 r2 id2 id2 (1 : R) xm2 xh2 y2.
Proof.
  split; [unfold C2, xh2; lra|]. split.
  - intro t. split.
    + apply span_mono with 1%nat; [lia|]. exists (fun _ => 3/4). unfold y2, gens, id2, xh2, sub. simpl. lra.
    + intros u _. assert (Dmax : D r2 id2 (1:R) xm2 (y2 t) = 5/16).
      { unfold D, y2. rewrite xm2_y2. unfold r2, id2. simpl. lra. }
      rewrite Dmax. unfold D. assert (M := proj2 (mm2 u) (/ 4) (Rle_refl _)).
      unfold r2, id2 in *. simpl in *.
      assert (Z := Rle_0_sqr (u + 3/4)). unfold Rsqr in Z. lra.
  - intro t. exists 1. split; [lra|]. unfold y2. rewrite xm2_y2. split.
    + destruct t; unfold segment, xh2; simpl; lra.
    + intros s Hs. unfold F, segment, id2, r2, sub, xh2. destruct t; simpl; nra.
Qed.

Example main_applies : forall N,
  gap r2 id2 id2 (1:R) xm2 xh2 y2 N <=
  gap r2 id2 id2 (1:R) xm2 xh2 y2 0 * Ek (fun _ => 1) 2 0 N.
Proof.
  intro N.
  apply (main_full_strongly_convex R_IPS R_IPS C2 r2 id2 id2 (1:R) xm2 1 xh2 y2 (fun _ => 0) (fun _ => 1) 0 2).
  - split; reflexivity.
  - intros x y. reflexivity.
  - lra.
  - exact sc2.
  - exact mm2.
  - exact alg2.
  - lra.
  - split; [|split]; [intros i j Hi; lia|intros i Hi; lia|]. intros u _. unfold id2. simpl.
    right. simpl in u. field.
Qed.
