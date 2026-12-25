(* ==================================================================
   Corollary "general smooth functions" (label gen), first bound, from
   first principles. Coq 8.18, standard library only.

   Main results
     corollary_gen          statement of the paper
     corollary_gen_maxmin   the same if P is only an infimum over
                            k-dimensional subspaces (footnote to (A))
     gen_first_order        the same with first order inequalities
     process_rate, potential_transfer
                            the abstract form used in the other files

   Additional hypotheses compared with the paper: none.
   Hypotheses of the paper that turned out not to be needed:
     - H complete, A bounded, f Frechet differentiable (directional
       derivatives represented by grad are enough);
     - the e_i need not be eigenvectors and E need not commute with A; only
       <u, A u> <= P |u|^2 for u orthogonal to e_1,...,e_k is used;
     - no gradient has to be nonzero; a zero gradient gets the direction 0;
     - A >= I is stated in corollary_gen but not used.
   Numbering: e 0, ..., e (k-1) are e_1, ..., e_k; v t is v_{t+1}.
   ================================================================== *)
Require Import Reals Lra Lia Psatz.
Open Scope R_scope.

(* ------------------------------------------------------------------ *)
(* Real inner product spaces (no completeness, no finite dimension)    *)
(* ------------------------------------------------------------------ *)

Record IPS := {
  vec :> Type;
  zero : vec;
  add : vec -> vec -> vec;
  smul : R -> vec -> vec;
  ip : vec -> vec -> R;
  add_comm : forall u v, add u v = add v u;
  add_assoc : forall u v w, add u (add v w) = add (add u v) w;
  add_zero : forall u, add u zero = u;
  add_opp : forall u, add u (smul (-1) u) = zero;
  smul_add : forall c u v, smul c (add u v) = add (smul c u) (smul c v);
  smul_plus : forall c d u, smul (c + d) u = add (smul c u) (smul d u);
  smul_mult : forall c d u, smul (c * d) u = smul c (smul d u);
  smul_one : forall u, smul 1 u = u;
  ip_sym : forall u v, ip u v = ip v u;
  ip_add : forall u v w, ip (add u v) w = ip u w + ip v w;
  ip_smul : forall c u v, ip (smul c u) v = c * ip u v;
  ip_pos : forall u, 0 <= ip u u;
  ip_def : forall u, ip u u = 0 -> u = zero
}.

Arguments zero {_}.
Arguments add {_} _ _.
Arguments smul {_} _ _.
Arguments ip {_} _ _.

Definition sub {H : IPS} (u v : H) : H := add u (smul (-1) v).

(* finite sums and linear combinations of the first n terms *)
Fixpoint rsum (a : nat -> R) (n : nat) : R :=
  match n with O => 0 | S m => rsum a m + a m end.

Fixpoint lincomb {H : IPS} (c : nat -> R) (g : nat -> H) (n : nat) : H :=
  match n with O => zero | S m => add (lincomb c g m) (smul (c m) (g m)) end.

Definition span {H : IPS} (g : nat -> H) (n : nat) (u : H) : Prop :=
  exists c : nat -> R, u = lincomb c g n.

Section Basics.
Context {H : IPS}.
Implicit Types u v w : H.

Lemma ip_zero_l : forall v, ip zero v = 0.
Proof.
  intro v. assert (E := ip_add H zero zero v). rewrite add_zero in E. lra.
Qed.
Lemma ip_zero_r : forall v, ip v zero = 0.
Proof. intro v. rewrite ip_sym. apply ip_zero_l. Qed.
Lemma ip_add_r : forall u v w, ip w (add u v) = ip w u + ip w v.
Proof. intros. rewrite ip_sym, ip_add, (ip_sym _ u), (ip_sym _ v). ring. Qed.
Lemma ip_smul_r : forall c u v, ip u (smul c v) = c * ip u v.
Proof. intros. rewrite ip_sym, ip_smul, (ip_sym _ v). ring. Qed.

Lemma vext : forall u v, ip (sub u v) (sub u v) = 0 -> u = v.
Proof.
  intros u v E. apply ip_def in E. unfold sub in E.
  rewrite <- (add_zero _ u), <- (add_opp _ v), (add_comm _ v), add_assoc, E.
  rewrite add_comm. apply add_zero.
Qed.
End Basics.

Ltac ips := unfold sub; repeat progress rewrite
  ?ip_add, ?ip_add_r, ?ip_smul, ?ip_smul_r, ?ip_zero_l, ?ip_zero_r.
Ltac ipsin E := unfold sub in E; repeat progress rewrite
  ?ip_add, ?ip_add_r, ?ip_smul, ?ip_smul_r, ?ip_zero_l, ?ip_zero_r in E.

Section Sums.
Lemma rsum_le : forall a b n, (forall i, (i < n)%nat -> a i <= b i) -> rsum a n <= rsum b n.
Proof.
  intros a b n; induction n; intros E; simpl; [lra|].
  assert (a n <= b n) by (apply E; lia).
  assert (rsum a n <= rsum b n) by (apply IHn; intros; apply E; lia). lra.
Qed.
Lemma rsum_ext : forall a b n, (forall i, (i < n)%nat -> a i = b i) -> rsum a n = rsum b n.
Proof.
  intros a b n; induction n; intros E; simpl; [reflexivity|].
  rewrite E by lia. rewrite IHn; [reflexivity|]. intros; apply E; lia.
Qed.
Lemma rsum_add : forall a b n, rsum (fun i => a i + b i) n = rsum a n + rsum b n.
Proof. intros a b n; induction n; simpl; [ring|]. rewrite IHn; ring. Qed.
Lemma rsum_scal : forall c a n, rsum (fun i => c * a i) n = c * rsum a n.
Proof. intros c a n; induction n; simpl; [ring|]. rewrite IHn; ring. Qed.
Lemma rsum_const : forall c n, rsum (fun _ => c) n = INR n * c.
Proof. intros c n; induction n; [simpl; ring|]. rewrite S_INR; simpl rsum; rewrite IHn; ring. Qed.
Lemma rsum_nonneg : forall a n, (forall i, (i < n)%nat -> 0 <= a i) -> 0 <= rsum a n.
Proof.
  intros a n E. apply Rle_trans with (rsum (fun _ => 0) n).
  - rewrite rsum_const. lra.
  - apply rsum_le; auto.
Qed.
Lemma rsum_zero : forall a n, (forall i, (i < n)%nat -> a i = 0) -> rsum a n = 0.
Proof. intros. rewrite (rsum_ext a (fun _ => 0)); auto. rewrite rsum_const; ring. Qed.
Lemma rsum_swap : forall (a : nat -> nat -> R) n m,
  rsum (fun i => rsum (fun j => a i j) m) n = rsum (fun j => rsum (fun i => a i j) n) m.
Proof.
  intros a n m; induction n; simpl.
  - rewrite rsum_zero; auto.
  - rewrite IHn, <- rsum_add. reflexivity.
Qed.
Lemma rsum_one : forall a n i, (i < n)%nat ->
  (forall j, (j < n)%nat -> j <> i -> a j = 0) -> rsum a n = a i.
Proof.
  intros a n i L E; induction n; [lia|]. simpl.
  destruct (Nat.eq_dec i n) as [->|D].
  - rewrite rsum_zero; [ring|]. intros; apply E; lia.
  - rewrite IHn, (E n); try lia; [ring|]. intros; apply E; lia.
Qed.
Lemma rsum_shift : forall a n, rsum (fun t => a (S t)) n = rsum a (S n) - a 0%nat.
Proof. intros a n; induction n; simpl in *; [ring|]. rewrite IHn; ring. Qed.
End Sums.

Section Geometry.
Context {H : IPS}.

Lemma ip_lincomb : forall c (g : nat -> H) n w,
  ip (lincomb c g n) w = rsum (fun i => c i * ip (g i) w) n.
Proof. intros c g n w; induction n; simpl; ips; [ring|]. rewrite IHn; ring. Qed.

Lemma lincomb_add : forall c d (g : nat -> H) n,
  add (lincomb c g n) (lincomb d g n) = lincomb (fun i => c i + d i) g n.
Proof.
  intros c d g n; induction n; simpl; [apply add_zero|].
  rewrite <- IHn. apply vext. ips. ring.
Qed.
Lemma lincomb_smul : forall a c (g : nat -> H) n,
  smul a (lincomb c g n) = lincomb (fun i => a * c i) g n.
Proof.
  intros a c g n; induction n; simpl; [|rewrite <- IHn]; apply vext; ips; ring.
Qed.
Lemma lincomb_ext : forall c d (g : nat -> H) n,
  (forall i, (i < n)%nat -> c i = d i) -> lincomb c g n = lincomb d g n.
Proof.
  intros c d g n; induction n; intros E; simpl; [reflexivity|].
  rewrite E by lia. rewrite IHn; [reflexivity|]. intros; apply E; lia.
Qed.

Lemma span_add : forall (g : nat -> H) n u v, span g n u -> span g n v -> span g n (add u v).
Proof. intros g n u v [c ->] [d ->]. eexists. apply lincomb_add. Qed.
Lemma span_smul : forall (g : nat -> H) n a u, span g n u -> span g n (smul a u).
Proof. intros g n a u [c ->]. eexists. apply lincomb_smul. Qed.
Lemma span_zero : forall (g : nat -> H) n, span g n zero.
Proof.
  intros g n. exists (fun _ => 0). induction n; simpl; [reflexivity|].
  rewrite <- IHn. apply vext. ips. ring.
Qed.
Lemma span_S : forall (g : nat -> H) n u, span g n u -> span g (S n) u.
Proof.
  intros g n u [c ->]. exists (fun i => if Nat.eqb i n then 0 else c i). simpl.
  rewrite Nat.eqb_refl.
  rewrite (lincomb_ext (fun i => if Nat.eqb i n then 0 else c i) c).
  - apply vext. ips. ring.
  - intros i Hi. destruct (Nat.eqb_spec i n); [lia|reflexivity].
Qed.
Lemma span_mono : forall (g : nat -> H) n m u, (n <= m)%nat -> span g n u -> span g m u.
Proof. intros g n m u L; induction L; auto. intro E. apply span_S; auto. Qed.
Lemma span_last : forall (g : nat -> H) n, span g (S n) (g n).
Proof.
  intros g n. exists (fun i => if Nat.eqb i n then 1 else 0). simpl. rewrite Nat.eqb_refl.
  rewrite (lincomb_ext _ (fun _ => 0)).
  - destruct (span_zero g n) as [c _]. 
    assert (Z : lincomb (fun _ => 0) g n = zero).
    { clear. induction n; simpl; [reflexivity|]. rewrite IHn. apply vext; ips; ring. }
    rewrite Z. apply vext. ips. ring.
  - intros i Hi. destruct (Nat.eqb_spec i n); [lia|reflexivity].
Qed.
Lemma span_gen : forall (g : nat -> H) n j, (j < n)%nat -> span g n (g j).
Proof. intros. apply span_mono with (S j); [lia|apply span_last]. Qed.

(* a vector orthogonal to the generators is orthogonal to the span *)
Lemma span_orth : forall (g : nat -> H) n u w,
  span g n u -> (forall j, (j < n)%nat -> ip (g j) w = 0) -> ip u w = 0.
Proof.
  intros g n u w [c ->] E. rewrite ip_lincomb. apply rsum_zero.
  intros i Hi. rewrite E by exact Hi. ring.
Qed.

(* Bessel's inequality for a pairwise orthogonal family of norms at most one *)
Lemma bessel : forall (v : nat -> H) n u,
  (forall i j, (i < n)%nat -> (j < n)%nat -> i <> j -> ip (v i) (v j) = 0) ->
  (forall i, (i < n)%nat -> ip (v i) (v i) <= 1) ->
  rsum (fun i => ip (v i) u * ip (v i) u) n <= ip u u.
Proof.
  intros v n u O U. set (c := fun i => ip (v i) u). set (w := lincomb c v n).
  assert (E1 : ip w u = rsum (fun i => c i * c i) n) by (unfold w; rewrite ip_lincomb; reflexivity).
  assert (E2 : ip w w <= rsum (fun i => c i * c i) n).
  { unfold w at 1. rewrite ip_lincomb. apply rsum_le. intros i Hi.
    rewrite (ip_sym _ (v i) w). unfold w. rewrite ip_lincomb.
    rewrite (rsum_one _ n i Hi).
    - assert (Q := U i Hi). assert (0 <= (c i * c i) * (1 - ip (v i) (v i))); [|nra].
      apply Rmult_le_pos; [apply Rle_0_sqr|lra].
    - intros j Hj D. rewrite O by auto. ring. }
  assert (P := ip_pos _ (sub u w)). ipsin P. rewrite (ip_sym _ u w) in P.
  unfold c in *. lra.
Qed.

Definition orthonormal (e : nat -> H) (k : nat) : Prop :=
  forall i j, (i < k)%nat -> (j < k)%nat -> ip (e i) (e j) = if Nat.eqb i j then 1 else 0.

(* the component of u orthogonal to e_0..e_{k-1} *)
Definition compl (e : nat -> H) (k : nat) (u : H) : H :=
  sub u (lincomb (fun i => ip (e i) u) e k).

Lemma ip_e_lincomb : forall (e : nat -> H) k c i, orthonormal e k -> (i < k)%nat ->
  ip (e i) (lincomb c e k) = c i.
Proof.
  intros e k c i O L. rewrite ip_sym, ip_lincomb, (rsum_one _ k i L).
  - rewrite (O i i L L), Nat.eqb_refl. ring.
  - intros j Hj D. rewrite (O j i Hj L). destruct (Nat.eqb_spec j i); [contradiction|ring].
Qed.
Lemma compl_orth : forall (e : nat -> H) k u i, orthonormal e k -> (i < k)%nat ->
  ip (e i) (compl e k u) = 0.
Proof. intros. unfold compl. ips. rewrite ip_e_lincomb by auto. ring. Qed.
Lemma compl_ip : forall (e : nat -> H) k u, orthonormal e k ->
  ip (compl e k u) u = ip u u - rsum (fun i => ip (e i) u * ip (e i) u) k.
Proof. intros. unfold compl. ips. rewrite ip_lincomb. ring. Qed.
Lemma compl_sq : forall (e : nat -> H) k u, orthonormal e k ->
  ip (compl e k u) (compl e k u) = ip (compl e k u) u.
Proof.
  intros e k u O. unfold compl at 2. unfold sub. rewrite ip_add_r, ip_smul_r.
  rewrite (ip_sym _ _ (lincomb _ _ _)), ip_lincomb, rsum_zero; [ring|].
  intros i Hi. rewrite compl_orth by auto. ring.
Qed.
End Geometry.

(* ------------------------------------------------------------------ *)
(* Scalar part: the recursion (Lemma rec)                              *)
(* ------------------------------------------------------------------ *)

Definition Theta (P : R) : R := (1 + sqrt (1 + 8 * P)) / 4.

Lemma Theta_eq : forall P, 1 <= P -> 2 * (Theta P * Theta P) = P + Theta P /\ 1 <= Theta P.
Proof.
  intros P HP. unfold Theta. assert (Q := sqrt_sqrt (1 + 8*P) ltac:(lra)).
  assert (3 <= sqrt (1 + 8*P)).
  { replace 3 with (sqrt (3*3)) by (rewrite sqrt_square; lra). apply sqrt_le_1; lra. }
  split; [nra|lra].
Qed.

Lemma Theta_le : forall P, 1 <= P -> Theta P <= sqrt (P / 2) + 1 / 2.
Proof.
  intros P HP. destruct (Theta_eq P HP) as [E1 E2].
  assert (Q := sqrt_sqrt (P/2) ltac:(lra)). assert (Q0 := sqrt_pos (P/2)).
  destruct (Rle_dec (Theta P) (sqrt (P/2) + 1/2)); [assumption|exfalso]. nra.
Qed.

(* nonnegative root of P x^2 + s x = h *)
Definition root (P s h : R) : R := (sqrt (s * s + 4 * P * h) - s) / (2 * P).

Lemma root_spec : forall P s h, 1 <= P -> 0 <= s -> 0 <= h ->
  0 <= root P s h /\ P * (root P s h * root P s h) + s * root P s h = h.
Proof.
  intros P s h HP Hs Hh. unfold root.
  assert (N : 0 <= s*s + 4*P*h) by nra.
  assert (Q := sqrt_sqrt _ N). set (q := sqrt (s*s+4*P*h)) in *.
  assert (0 <= q) by apply sqrt_pos. split.
  - apply Rmult_le_pos; [|apply Rlt_le, Rinv_0_lt_compat; lra]. nra.
  - replace (P * ((q - s)/(2*P) * ((q - s)/(2*P))) + s * ((q-s)/(2*P))) with ((q*q - s*s)/(4*P)) by (field; lra).
    rewrite Q. field. lra.
Qed.

Lemma root_le_one : forall P s c, 1 <= P -> 0 <= s -> c <= 1 -> 0 <= s + c -> root P s (c + s) <= 1.
Proof.
  intros P s c HP Hs Hc Hh. destruct (root_spec P s (c+s)) as [A B]; try lra.
  destruct (Rle_dec (root P s (c+s)) 1); [assumption|exfalso]. nra.
Qed.

Lemma root_ge : forall P s c, 1 <= P -> 0 <= s <= 1 -> 0 <= c <= 1 ->
  (c + s) / (2 * Theta P) <= root P s (c + s).
Proof.
  intros P s c HP Hs Hc. destruct (root_spec P s (c+s)) as [A B]; try lra.
  destruct (Theta_eq P HP) as [E1 E2]. set (T := Theta P) in *. set (x := root P s (c+s)) in *.
  set (z := (c+s)/(2*T)). assert (Z : c + s = 2*T*z) by (unfold z; field; lra).
  assert (Z0 : 0 <= z). { unfold z. apply Rmult_le_pos; [lra|]. apply Rlt_le, Rinv_0_lt_compat; lra. }
  destruct (Rle_dec z x) as [|L]; [assumption|exfalso].
  assert (L' : x < z) by lra.
  (* P z^2 + s z <= P z^2 + z <= 2 T z because T z <= 1 *)
  assert (Tz : T * z <= 1) by lra.
  assert (M1 : P * (z*z) + s * z <= 2 * T * z).
  { assert (s * z <= z) by nra.
    assert (T * z * (P*z + 1 - 2*T) <= 0); [|nra].
    assert (T * (P*z+1-2*T) <= 0).
    { replace (T*(P*z+1-2*T)) with (P*(T*z) + T - 2*(T*T)) by ring. rewrite E1. nra. }
    replace (T*z*(P*z+1-2*T)) with (z * (T*(P*z+1-2*T))) by ring. nra. }
  assert (P * (x*x) + s*x < P*(z*z) + s*z); [|lra].
  assert (x*x < z*z) by nra. assert (s*x <= s*z) by nra. nra.
Qed.

Section Recursion.
Variables (P : R) (s gam G L : nat -> R).
Hypothesis HP : 1 <= P.
Hypothesis Hs : forall t, 0 <= s t <= 1.
Hypothesis HG : forall t, 0 <= G t.
Hypothesis Hgam : forall t, 0 <= gam t.
Definition prev (t : nat) : R := match t with O => 0 | S j => s j end.
Definition theta (t : nat) : R := root P (prev t) (s t + prev t).
(* L plays the role of f(y_t) = - L_t *)
Hypothesis gain : forall t, s t * (G t + G (S t)) <= 2 * P * (L t - L (S t)).
Hypothesis step : forall t,
  gam (S t) <= (1 - theta t) * gam t + / 2 * (theta t * theta t) * G t - (L t - L (S t)).

Lemma prev_range : forall t, 0 <= prev t <= 1.
Proof. intros [|t]; simpl; [lra|apply Hs]. Qed.

Lemma theta_range : forall t, 0 <= theta t <= 1.
Proof.
  intro t. assert (A := Hs t). assert (B := prev_range t). unfold theta. split.
  - apply root_spec; lra.
  - apply root_le_one; lra.
Qed.

Lemma recursion_sum : forall N,
  gam N + prev N / (2 * P) * G N <= gam 0%nat * exp (- rsum theta N).
Proof.
  induction N.
  - simpl. rewrite Ropp_0, exp_0. lra.
  - simpl rsum. set (Q := gam N + prev N / (2*P) * G N) in *.
    assert (T := theta_range N). assert (PR := prev_range N). assert (S1 := Hs N).
    destruct (root_spec P (prev N) (s N + prev N)) as [_ E]; try lra. fold (theta N) in E.
    set (x := theta N) in *.
    assert (GG := gain N). assert (ST := step N). fold x in ST.
    assert (K : gam (S N) + prev (S N) / (2*P) * G (S N) <= (1 - x) * Q).
    { unfold Q. simpl prev.
      assert (E2 : / 2 * (x*x) * G N = (s N + prev N - prev N * x) / (2*P) * G N).
      { rewrite <- E. field. lra. }
      assert (GG' : s N / (2*P) * (G N + G (S N)) <= L N - L (S N)).
      { apply Rmult_le_reg_l with (2*P); [lra|].
        replace (2*P*(s N/(2*P)*(G N + G (S N)))) with (s N * (G N + G (S N))) by (field; lra). lra. }
      replace ((1-x)*(gam N + prev N/(2*P)*G N)) with
        ((1-x)*gam N + (s N + prev N - prev N * x)/(2*P)*G N - s N/(2*P) * G N) by (field; lra).
      lra. }
    assert (Q0 : 0 <= Q).
    { unfold Q. assert (0 <= prev N / (2*P) * G N); [|assert (Z := Hgam N); lra].
      apply Rmult_le_pos; [|apply HG]. apply Rmult_le_pos; [lra|].
      apply Rlt_le, Rinv_0_lt_compat; lra. }
    assert (X : 1 - x <= exp (- x)) by (assert (Z := exp_ineq1_le (-x)); lra).
    replace (- (rsum theta N + x)) with (- rsum theta N + - x) by ring. rewrite exp_plus.
    assert (0 < exp (-x)) by apply exp_pos.
    apply Rle_trans with (1 := K). apply Rle_trans with (exp (-x) * Q); [nra|].
    rewrite <- Rmult_assoc, (Rmult_comm _ (exp (-x))). apply Rmult_le_compat_l; lra.
Qed.

Lemma recursion : forall N,
  gam N <= gam 0%nat * exp (- (rsum s N - / 2) / Theta P).
Proof.
  intro N. destruct (Theta_eq P HP) as [_ T1].
  assert (A : (rsum s N - /2) / Theta P <= rsum theta N).
  { assert (B : rsum (fun t => (s t + prev t) / (2 * Theta P)) N <= rsum theta N).
    { apply rsum_le. intros t _. apply root_ge; auto using prev_range. }
    assert (C : rsum (fun t => (s t + prev t) / (2 * Theta P)) N = (2 * rsum s N - prev N)/(2*Theta P)).
    { clear B. induction N; simpl.
      - field. lra.
      - rewrite IHN. field. lra. }
    rewrite C in B. apply Rle_trans with (2 := B).
    assert (PR := prev_range N).
    replace ((2*rsum s N - prev N)/(2*Theta P)) with ((rsum s N - / 2 * prev N) / Theta P) by (field; lra).
    apply Rmult_le_compat_r; [apply Rlt_le, Rinv_0_lt_compat; lra|lra]. }
  assert (R := recursion_sum N).
  assert (0 <= prev N / (2*P) * G N).
  { apply Rmult_le_pos; [|apply HG]. apply Rmult_le_pos; [apply prev_range|].
    apply Rlt_le, Rinv_0_lt_compat; lra. }
  apply Rle_trans with (gam 0%nat * exp (- rsum theta N)); [lra|].
  apply Rmult_le_compat_l; [apply Hgam|].
  replace (- (rsum s N - /2) / Theta P) with (- ((rsum s N - /2)/Theta P)) by (field; lra).
  destruct (Rle_lt_or_eq_dec _ _ A) as [LT|EQ].
  - apply Rlt_le, exp_increasing. lra.
  - rewrite EQ. lra.
Qed.
End Recursion.

(* ------------------------------------------------------------------ *)
(* Functions with 1/2|.|^2 <= f <= 1/2<., (I+B) .> in the convex order *)
(* ------------------------------------------------------------------ *)

(* psi = f - 1/2|.|^2 is convex and 1/2<.,B.> - psi is convex, both written
   as first order inequalities with the gradient grad y - y of psi. *)
Definition psi_of {H : IPS} (f : H -> R) (y : H) : R := f y - / 2 * ip y y.

Definition lower_bound {H : IPS} (f : H -> R) (grad : H -> H) : Prop :=
  forall y z, psi_of f z >= psi_of f y + ip (sub (grad y) y) (sub z y).

Definition upper_bound {H : IPS} (f : H -> R) (grad B : H -> H) : Prop :=
  forall y z, psi_of f z <= psi_of f y + ip (sub (grad y) y) (sub z y)
                          + / 2 * ip (sub z y) (B (sub z y)).

Definition linear {H : IPS} (B : H -> H) : Prop :=
  (forall u v, B (add u v) = add (B u) (B v)) /\ (forall c u, B (smul c u) = smul c (B u)).

Section Coc.
Context {H : IPS}.
Variables (f : H -> R) (grad B : H -> H).
Hypothesis Blin : linear B.
Hypothesis low : lower_bound f grad.
Hypothesis upp : upper_bound f grad B.

Lemma strong_convexity : forall y z,
  f z >= f y + ip (grad y) (sub z y) + / 2 * ip (sub z y) (sub z y).
Proof.
  intros y z. assert (E := low y z). unfold psi_of in E. ipsin E. ips.
  rewrite (ip_sym _ z y) in *. lra.
Qed.

(* Lemma coc, without inverse operators *)
Lemma coc : forall y z zeta s,
  f y - f z - ip (grad z) (sub y z) >=
  s * ip (sub (grad y) (grad z)) zeta - / 2 * (s * s) * (ip zeta zeta + ip zeta (B zeta)).
Proof.
  intros y z zeta s. set (x := add y (smul (- s) zeta)).
  assert (L := low z x). assert (U := upp y x).
  assert (X : sub x y = smul (- s) zeta) by (unfold x; apply vext; ips; ring).
  rewrite X in U. rewrite (proj2 Blin) in U.
  assert (N := ip_pos _ (sub (sub y z) (smul s zeta))).
  unfold psi_of in *. unfold x in *. ipsin L. ipsin U. ipsin N. ips.
  rewrite ?(ip_sym _ zeta y), ?(ip_sym _ zeta z), ?(ip_sym _ z y) in *. nra.
Qed.

(* derivative along a line at a minimum of f on that line *)
Lemma line_min : forall y h, (forall s, f y <= f (add y (smul s h))) -> ip (grad y) h = 0.
Proof.
  intros y h M. set (b := ip h h + ip h (B h)). set (a := ip (grad y) h).
  assert (Q : forall s, 0 <= s * a + / 2 * (s * s) * b).
  { intro s. assert (U := upp y (add y (smul s h))). specialize (M s).
    assert (X : sub (add y (smul s h)) y = smul s h) by (apply vext; ips; ring).
    rewrite X, (proj2 Blin) in U. unfold psi_of in U. ipsin U.
    rewrite (ip_sym _ h y) in U. unfold a, b. lra. }
  assert (B0 : 0 <= b).
  { assert (Q1 := Q 1). assert (Q2 := Q (-1)). lra. }
  destruct (Req_dec a 0) as [|N]; [assumption|exfalso].
  assert (Q1 := Q (- a / (b + 1))).
  replace (- a / (b+1) * a + /2 * (- a/(b+1) * (- a/(b+1))) * b)
    with (- (a * a) * (b + 2) / (2 * ((b+1) * (b+1)))) in Q1 by (field; lra).
  assert (0 < a * a) by nra.
  assert (0 < (a*a) * (b+2) / (2*((b+1)*(b+1)))).
  { apply Rmult_lt_0_compat; [nra|]. apply Rinv_0_lt_compat. nra. }
  replace (- (a*a)*(b+2)/(2*((b+1)*(b+1)))) with (- ((a*a)*(b+2)/(2*((b+1)*(b+1))))) in Q1 by (field; lra).
  lra.
Qed.

(* conversely, a vanishing derivative on a subspace gives a minimum there *)
Lemma orth_min : forall y z, ip (grad y) (sub z y) = 0 -> f y <= f z.
Proof.
  intros y z E. assert (S := strong_convexity y z). rewrite E in S.
  assert (Q := ip_pos _ (sub z y)). lra.
Qed.

Section Pair.
Variables (e : nat -> H) (k : nat) (P : R).
Hypothesis HP : 1 <= P.
Hypothesis He : orthonormal e k.
Hypothesis Hout : forall u, (forall i, (i < k)%nat -> ip (e i) u = 0) ->
  ip u (B u) <= (P - 1) * ip u u.

(* gain between two points: only the part of the difference of the gradients
   orthogonal to the outliers counts *)
Lemma pair_gain : forall y z, ip (grad z) (sub y z) = 0 ->
  2 * P * (f y - f z) >=
  ip (sub (grad y) (grad z)) (sub (grad y) (grad z))
  - rsum (fun i => ip (e i) (sub (grad y) (grad z)) * ip (e i) (sub (grad y) (grad z))) k.
Proof.
  intros y z E. set (D := sub (grad y) (grad z)). rewrite <- compl_ip by exact He.
  set (zeta := compl e k D).
  assert (C := coc y z zeta (/ P)). fold D in C. rewrite E in C.
  assert (O := Hout zeta (fun i Hi => compl_orth e k D i He Hi)).
  assert (N : ip zeta zeta = ip zeta D) by (apply compl_sq; exact He).
  rewrite (ip_sym _ D zeta), <- N in C. rewrite <- N.
  set (q := ip zeta zeta) in *. set (b := ip zeta (B zeta)) in *.
  assert (IP : 0 < / P) by (apply Rinv_0_lt_compat; lra).
  assert (C2 : f y - f z >= / P * q - / 2 * (/ P * / P) * (P * q)).
  { assert (/ P * / P * (q + b) <= / P * / P * (P * q)); [|lra].
    apply Rmult_le_compat_l; [nra|lra]. }
  replace (/ P * q - /2 * (/ P * / P) * (P * q)) with (/ (2*P) * q) in C2 by (field; lra).
  apply Rle_ge. apply Rge_le in C2. apply Rmult_le_compat_l with (r := 2*P) in C2; [|lra].
  replace (2*P*(/(2*P)*q)) with q in C2 by (field; lra). exact C2.
Qed.
End Pair.
End Coc.

(* from (ratefree) to the number of iterations (relgap) *)
Lemma relative_scalar : forall (P d W g : R) (k N : nat) eps, 1 <= P -> 0 <= d <= W -> 0 < eps <= 1 ->
  INR N >= 2 * INR k + 5 / 2 + (sqrt (P / 2) + 1 / 2) * ln (2 * (INR k + 1) * P / eps) ->
  ((2 * k < N)%nat -> g <= 2 * (INR k + 1) * P * d * exp (- (INR N - 2 * INR k - 5 / 2) / Theta P)) ->
  g <= eps * W.
Proof.
  intros P d W g k N eps HP Hd He0 HN Hg. destruct (Theta_eq P HP) as [_ T1]. assert (T2 := Theta_le P HP).
  assert (K0 := pos_INR k). set (c := 2 * (INR k + 1) * P) in *.
  assert (C2 : 2 <= c) by (unfold c; nra).
  assert (Cp : 0 < c / eps) by (apply Rmult_lt_0_compat; [lra|apply Rinv_0_lt_compat; lra]).
  assert (Ce : 1 < c / eps).
  { apply Rmult_lt_reg_r with eps; [lra|]. unfold Rdiv. rewrite Rmult_assoc, Rinv_l by lra. lra. }
  assert (Ln : 0 < ln (c / eps)) by (rewrite <- ln_1; apply ln_increasing; lra).
  assert (NK : (2 * k < N)%nat).
  { apply INR_lt. rewrite mult_INR. simpl (INR 2).
    assert (0 <= (sqrt (P / 2) + 1 / 2) * ln (c / eps)) by (apply Rmult_le_pos; lra). lra. }
  apply Rle_trans with (1 := Hg NK).
  assert (LE : - (INR N - 2 * INR k - 5 / 2) / Theta P <= - ln (c / eps)).
  { apply Rmult_le_reg_l with (Theta P); [lra|].
    replace (Theta P * (- (INR N - 2 * INR k - 5 / 2) / Theta P)) with (- (INR N - 2 * INR k - 5 / 2)) by (field; lra).
    assert (Theta P * ln (c / eps) <= (sqrt (P/2) + 1/2) * ln (c / eps)) by (apply Rmult_le_compat_r; lra). lra. }
  assert (LX : exp (- (INR N - 2 * INR k - 5 / 2) / Theta P) <= eps / c).
  { apply Rle_trans with (exp (- ln (c / eps))).
    - destruct (Rle_lt_or_eq_dec _ _ LE) as [LT|EQ]; [apply Rlt_le, exp_increasing; exact LT|rewrite EQ; lra].
    - rewrite exp_Ropp, exp_ln by exact Cp. right. field. lra. }
  apply Rle_trans with (c * d * (eps / c)).
  - apply Rmult_le_compat_l; [apply Rmult_le_pos; lra|exact LX].
  - replace (c * d * (eps / c)) with (eps * d) by (field; lra). apply Rmult_le_compat_l; lra.
Qed.

(* ------------------------------------------------------------------ *)
(* The process: gradients pairwise orthogonal and orthogonal to all     *)
(* earlier points                                                       *)
(* ------------------------------------------------------------------ *)

Section Process.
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

Definition g t := grad (y t).
Definition G t := ip (g t) (g t).
(* direction v_{t+1} of the paper; it has norm 0 if the gradient vanishes *)
Definition v t : H := smul (/ sqrt (G t)) (g t).
Definition a t := rsum (fun i => ip (e i) (v t) * ip (e i) (v t)) k.
Definition vs t := Rmax 0 (1 - a t - a (S t)).

Lemma G_pos : forall t, 0 <= G t.
Proof. intro; apply ip_pos. Qed.

Lemma Ogg_all : forall i j, i <> j -> ip (g i) (g j) = 0.
Proof.
  intros i j D. unfold g. destruct (Nat.lt_ge_cases j i).
  - apply Ogg; assumption.
  - rewrite ip_sym. apply Ogg. lia.
Qed.

Lemma v_orth : forall i j, i <> j -> ip (v i) (v j) = 0.
Proof. intros. unfold v. ips. rewrite Ogg_all by assumption. ring. Qed.

Lemma v_norm : forall i, ip (v i) (v i) <= 1.
Proof.
  intro i. unfold v. ips. fold (G i). destruct (Req_dec (G i) 0) as [E|E].
  - rewrite E at 3. lra.
  - assert (Q := sqrt_sqrt (G i) (G_pos i)). assert (sqrt (G i) <> 0).
    { intro Z. rewrite Z in Q. lra. }
    rewrite <- Q at 3. right. field. assumption.
Qed.

Lemma g_v : forall i u, ip u (g i) = sqrt (G i) * ip u (v i).
Proof.
  intros i u. destruct (Req_dec (G i) 0) as [E|E].
  - rewrite E, sqrt_0. assert (Z := ip_def _ _ E). rewrite Z. ips. ring.
  - unfold v. ips. field. intro Z.
    assert (Q := sqrt_sqrt (G i) (G_pos i)). rewrite Z in Q. lra.
Qed.

Lemma a_pos : forall t, 0 <= a t.
Proof. intro. apply rsum_nonneg. intros. apply Rle_0_sqr. Qed.

(* the trace estimate: sum of a_j is at most k *)
Lemma a_sum : forall n, rsum a n <= INR k.
Proof.
  intro n. unfold a. rewrite rsum_swap. rewrite <- (Rmult_1_r (INR k)), <- rsum_const.
  apply rsum_le. intros i Hi.
  assert (Be := bessel v n (e i) (fun i j _ _ D => v_orth i j D) (fun i _ => v_norm i)).
  rewrite (He i i Hi Hi), Nat.eqb_refl in Be.
  rewrite (rsum_ext _ (fun j => ip (v j) (e i) * ip (v j) (e i))); [exact Be|].
  intros. rewrite (ip_sym _ (e i)). reflexivity.
Qed.

Lemma vs_range : forall t, 0 <= vs t <= 1.
Proof.
  intro t. unfold vs. assert (A1 := a_pos t). assert (A2 := a_pos (S t)). split.
  - apply Rmax_l.
  - apply Rmax_lub; lra.
Qed.

Lemma vs_sum : forall N, INR N - 2 * INR k <= rsum vs N.
Proof.
  intro N. apply Rle_trans with (rsum (fun t => 1 + ((-1) * a t + (-1) * a (S t))) N).
  - rewrite !rsum_add, !rsum_scal, rsum_const, rsum_shift.
    assert (A1 := a_sum N). assert (A2 := a_sum (S N)). assert (A0 := a_pos 0). lra.
  - apply rsum_le. intros t _. unfold vs. eapply Rle_trans; [|apply Rmax_r]. lra.
Qed.

Lemma pair_gain_y : forall s t, (s < t)%nat ->
  2 * P * (f (y s) - f (y t)) >= G s + G t
  - rsum (fun i => ip (e i) (sub (g s) (g t)) * ip (e i) (sub (g s) (g t))) k.
Proof.
  intros s t L. assert (E : ip (grad (y t)) (sub (y s) (y t)) = 0).
  { ips. rewrite !Oy by lia. ring. }
  assert (Q := pair_gain f grad B Blin low upp e k P HP He Hout _ _ E).
  fold (g s) (g t) in Q.
  replace (ip (sub (g s) (g t)) (sub (g s) (g t))) with (G s + G t) in Q; [exact Q|].
  ips. rewrite (Ogg_all s t), (Ogg_all t s) by lia. unfold G. ring.
Qed.

(* inequality (twograd) *)
Lemma twograd : forall t, vs t * (G t + G (S t)) <= 2 * P * (f (y t) - f (y (S t))).
Proof.
  intro t. assert (Q := pair_gain_y t (S t) ltac:(lia)).
  assert (Q2 : rsum (fun i => ip (e i) (sub (g t) (g (S t))) * ip (e i) (sub (g t) (g (S t)))) k
     <= (G t + G (S t)) * (a t + a (S t))).
  { unfold a. rewrite <- rsum_add, <- rsum_scal. apply rsum_le. intros i _. ips.
    rewrite !g_v. assert (Q1 := sqrt_sqrt (G t) (G_pos t)).
    assert (Q3 := sqrt_sqrt (G (S t)) (G_pos (S t))).
    set (p := sqrt (G t)) in *. set (q := sqrt (G (S t))) in *.
    rewrite <- Q1, <- Q3. set (m := ip (e i) (v t)). set (n := ip (e i) (v (S t))).
    assert (Z := Rle_0_sqr (p * n + q * m)). unfold Rsqr in Z. nra. }
  assert (D : 0 <= f (y t) - f (y (S t))).
  { assert (M := orth_min f grad low (y (S t)) (y t)).
    assert (E : ip (grad (y (S t))) (sub (y t) (y (S t))) = 0).
    { ips. rewrite !Oy by lia. ring. }
    specialize (M E). lra. }
  assert (P1 := G_pos t). assert (P2 := G_pos (S t)).
  unfold vs. destruct (Rle_dec 0 (1 - a t - a (S t))) as [L|L].
  - rewrite Rmax_right by lra. nra.
  - rewrite Rmax_left by lra. nra.
Qed.

(* Any sequence gam with the one-step inequality of Lemma step decays *)
Theorem process_rate : forall gam : nat -> R,
  (forall t, 0 <= gam t) ->
  (forall t th, 0 <= th <= 1 -> th = theta P vs t ->
     gam (S t) <= (1 - th) * gam t + / 2 * (th * th) * G t - (f (y t) - f (y (S t)))) ->
  forall N, gam N <= gam 0%nat * exp (- (INR N - 2 * INR k - / 2) / Theta P).
Proof.
  intros gam Hg Hst N.
  assert (R := recursion P vs gam G (fun t => f (y t)) HP vs_range G_pos Hg twograd
     (fun t => Hst t _ (theta_range P vs HP vs_range t) eq_refl) N).
  apply Rle_trans with (1 := R). apply Rmult_le_compat_l; [apply Hg|].
  destruct (Theta_eq P HP) as [_ T1]. assert (S1 := vs_sum N).
  assert (LE : - (rsum vs N - / 2) / Theta P <= - (INR N - 2 * INR k - / 2) / Theta P).
  { apply Rmult_le_compat_r; [apply Rlt_le, Rinv_0_lt_compat; lra|lra]. }
  destruct (Rle_lt_or_eq_dec _ _ LE) as [LT|EQ].
  - apply Rlt_le, exp_increasing. exact LT.
  - rewrite EQ. lra.
Qed.

(* The bound without the first value of gam: (ratefree) of the paper *)
Lemma first_index : forall (q : nat -> R) c n,
  (exists t, (t < n)%nat /\ q t < c /\ forall j, (j < t)%nat -> c <= q j) \/
  (forall j, (j < n)%nat -> c <= q j).
Proof.
  intros q c n. induction n as [|n IH]; [right; intros; lia|].
  destruct IH as [[t [T1 T2]]|Q]; [left; exists t; split; [lia|exact T2]|].
  destruct (Rlt_dec (q n) c) as [L|L].
  - left. exists n. split; [lia|]. split; [exact L|exact Q].
  - right. intros j Hj. destruct (Nat.eq_dec j n) as [->|Ne]; [lra|apply Q; lia].
Qed.

Lemma rsum_split : forall (q : nat -> R) m n, rsum q (m + n) = rsum q m + rsum (fun i => q (m + i)%nat) n.
Proof.
  intros q m n. induction n as [|n IH]; [rewrite Nat.add_0_r; simpl; ring|].
  rewrite Nat.add_succ_r. simpl. rewrite IH. ring.
Qed.

Theorem process_free : forall (gam : nat -> R) (ystar : H),
  (forall t, 0 <= gam t) ->
  (forall t th, 0 <= th <= 1 ->
     gam (S t) <= (1 - th) * gam t + / 2 * (th * th) * G t - (f (y t) - f (y (S t)))) ->
  (forall u, f ystar <= f u) ->
  forall N, (2 * k < N)%nat ->
  gam N <= 2 * (INR k + 1) * P * (f (y 0%nat) - f ystar) * exp (- (INR N - 2 * INR k - 5 / 2) / Theta P).
Proof.
  intros gam ystar Hg Hst Hmin N HN.
  set (s := 2 * (INR k + 1)). assert (K0 := pos_INR k). assert (S2 : 2 <= s) by (unfold s; lra).
  set (q := fun t => a t + a (S t)).
  assert (Q0 : forall t, 0 <= q t) by (intro t; unfold q; assert (A1 := a_pos t); assert (A2 := a_pos (S t)); lra).
  assert (Qs : forall n, rsum q n <= 2 * INR k).
  { intro n. unfold q. rewrite rsum_add, rsum_shift.
    assert (A1 := a_sum n). assert (A2 := a_sum (S n)). assert (A0 := a_pos 0). lra. }
  assert (Si : s * / s = 1) by (apply Rinv_r; lra).
  assert (I0 : 0 < / s) by (apply Rinv_0_lt_compat; lra).
  assert (I1 : / s <= 1 / 2) by nra.
  assert (Low : forall n, (forall j, (j < n)%nat -> 1 - / s <= q j) -> INR n * (1 - / s) <= rsum q n).
  { intros n Hn. rewrite <- rsum_const. apply rsum_le. exact Hn. }
  (* the first step with few outlier components *)
  destruct (first_index q (1 - / s) (S (2 * k))) as [[t0 [T1 [T2 T3]]]|Bad].
  2:{ exfalso. assert (L := Low _ Bad). assert (U := Qs (S (2 * k))).
      rewrite S_INR, mult_INR in L. simpl (INR 2) in L.
      assert (Z : (2 * INR k + 1) * / s < 1) by (unfold s in *; nra). lra. }
  assert (T0 : INR t0 <= 2 * INR k).
  { replace (2 * INR k) with (INR (2 * k)) by (rewrite mult_INR; simpl; ring). apply le_INR. lia. }
  (* f decreases along y *)
  assert (Mo : forall t, f (y (S t)) <= f (y t)).
  { intro t. assert (E : ip (grad (y (S t))) (sub (y t) (y (S t))) = 0) by (ips; rewrite !Oy by lia; ring).
    assert (M := orth_min f grad low (y (S t)) (y t) E). lra. }
  assert (Mo0 : f (y t0) <= f (y 0%nat)).
  { clear - Mo. induction t0 as [|t IH]; [lra|]. assert (M := Mo t). lra. }
  set (Df := f (y 0%nat) - f ystar).
  assert (Start : gam (S t0) <= s * P * Df).
  { assert (T := twograd t0). assert (St := Hst t0 1 ltac:(lra)). assert (Mt := Mo t0).
    assert (V : / s <= vs t0) by (unfold vs; eapply Rle_trans; [|apply Rmax_r]; unfold q in T2; lra).
    assert (G1 := G_pos t0). assert (G2 := G_pos (S t0)).
    assert (W : / s * G t0 <= 2 * P * (f (y t0) - f (y (S t0)))) by nra.
    assert (W2 : G t0 <= s * (2 * P * (f (y t0) - f (y (S t0))))).
    { apply Rmult_le_compat_l with (r := s) in W; [|lra]. rewrite <- Rmult_assoc, Si in W. lra. }
    assert (Ms := Hmin (y (S t0))).
    assert (W3 : s * P * (f (y t0) - f (y (S t0))) <= s * P * Df) by (apply Rmult_le_compat_l; [nra|unfold Df; lra]).
    lra. }
  (* the recursion from the next step on *)
  destruct (Nat.le_exists_sub (S t0) N ltac:(lia)) as [n [En _]].
  set (c := S t0) in *.
  assert (R := recursion P (fun i => vs (c + i)%nat) (fun i => gam (c + i)%nat) (fun i => G (c + i)%nat)
     (fun i => f (y (c + i)%nat)) HP (fun i => vs_range (c + i)%nat) (fun i => G_pos (c + i)%nat)
     (fun i => Hg (c + i)%nat)).
  cbv beta in R. rewrite !Nat.add_0_r in R.
  assert (R1 := R (fun i => eq_ind_r (fun m => vs (c + i)%nat * (G (c + i)%nat + G m) <=
       2 * P * (f (y (c + i)%nat) - f (y m))) (twograd (c + i)%nat) (Nat.add_succ_r c i))).
  assert (R2 := R1 (fun i => eq_ind_r (fun m => gam m <= (1 - theta P (fun j => vs (c + j)%nat) i) * gam (c + i)%nat
       + / 2 * (theta P (fun j => vs (c + j)%nat) i * theta P (fun j => vs (c + j)%nat) i) * G (c + i)%nat
       - (f (y (c + i)%nat) - f (y m)))
       (Hst (c + i)%nat _ (theta_range P (fun j => vs (c + j)%nat) HP (fun j => vs_range (c + j)%nat) i))
       (Nat.add_succ_r c i)) n).
  replace (c + n)%nat with N in R2 by lia.
  assert (Sum : INR N - 2 * INR k - 2 <= rsum (fun i => vs (c + i)%nat) n).
  { assert (B1 : rsum (fun i => 1 + (-1) * q (c + i)%nat) n <= rsum (fun i => vs (c + i)%nat) n).
    { apply rsum_le. intros i _. unfold vs, q. eapply Rle_trans; [|apply Rmax_r]. lra. }
    rewrite rsum_add, rsum_scal, rsum_const in B1.
    assert (B2 := Qs (c + n)%nat). rewrite rsum_split in B2.
    assert (B3 : INR t0 * (1 - / s) <= rsum q c).
    { unfold c. simpl. assert (L := Low t0 T3). assert (Q1 := Q0 t0). lra. }
    assert (B4 : INR N = INR t0 + 1 + INR n) by (rewrite En, plus_INR; unfold c; rewrite S_INR; ring).
    assert (B5 : INR t0 * / s <= 1) by (unfold s in *; nra). lra. }
  apply Rle_trans with (1 := R2).
  destruct (Theta_eq P HP) as [_ Th1].
  assert (LE : - (rsum (fun i => vs (c + i)%nat) n - / 2) / Theta P <= - (INR N - 2 * INR k - 5 / 2) / Theta P).
  { apply Rmult_le_compat_r; [apply Rlt_le, Rinv_0_lt_compat; lra|lra]. }
  assert (LX : exp (- (rsum (fun i => vs (c + i)%nat) n - / 2) / Theta P) <= exp (- (INR N - 2 * INR k - 5 / 2) / Theta P)).
  { destruct (Rle_lt_or_eq_dec _ _ LE) as [LT|EQ]; [apply Rlt_le, exp_increasing; exact LT|rewrite EQ; lra]. }
  apply Rmult_le_compat; [apply Hg|apply Rlt_le, exp_pos|exact Start|exact LX].
Qed.

(* Lemma step (b) and the bound for f(y_N) - min f *)
Section Phi.
Variables (ystar z0 : H).
Hypothesis Hmin : forall u, f ystar <= f u.
Hypothesis Oz0 : forall t, ip (grad (y t)) z0 = 0.
Variable th : nat -> R.
Hypothesis Hth : forall t, 0 <= th t <= 1.

Fixpoint z (t : nat) : H :=
  match t with
  | O => z0
  | S j => add (smul (1 - th j) (z j)) (smul (th j) (sub (y j) (grad (y j))))
  end.

Lemma z_orth : forall t s, (t <= s)%nat -> ip (grad (y s)) (z t) = 0.
Proof.
  induction t; intros s L; simpl; [apply Oz0|]. ips.
  rewrite IHt, Oy, Ogg by lia. ring.
Qed.

Definition Phi t := f (y t) - f ystar + / 2 * ip (sub ystar (z t)) (sub ystar (z t)).

Lemma Phi_pos : forall t, 0 <= Phi t.
Proof.
  intro t. unfold Phi. assert (A := Hmin (y t)). assert (B1 := ip_pos _ (sub ystar (z t))). lra.
Qed.

Lemma Phi_step : forall t,
  Phi (S t) <= (1 - th t) * Phi t + / 2 * (th t * th t) * G t - (f (y t) - f (y (S t))).
Proof.
  intro t. unfold Phi. simpl z. assert (T := Hth t). set (x := th t) in *.
  assert (Sc := strong_convexity f grad low (y t) ystar).
  assert (O1 := z_orth t t ltac:(lia)). assert (O2 := Oy t t ltac:(lia)).
  assert (N := ip_pos _ (sub (z t) (y t))).
  assert (M : x * (f (y t) - f ystar + ip (grad (y t)) (sub ystar (y t))
     + / 2 * ip (sub ystar (y t)) (sub ystar (y t))) <= 0).
  { rewrite <- (Rmult_0_r x). apply Rmult_le_compat_l; lra. }
  assert (N2 : 0 <= x * (1 - x) * ip (sub (z t) (y t)) (sub (z t) (y t))).
  { apply Rmult_le_pos; [nra|exact N]. }
  unfold G, g. clear Sc N. ipsin M. ipsin N2. ips.
  assert (S1 := ip_sym _ ystar (grad (y t))). assert (S2 := ip_sym _ (y t) (grad (y t))).
  assert (S3 := ip_sym _ (z t) (grad (y t))). assert (S4 := ip_sym _ (y t) ystar).
  assert (S5 := ip_sym _ (z t) ystar). assert (S6 := ip_sym _ (z t) (y t)).
  rewrite ?S1, ?S2, ?S3, ?S4, ?S5, ?S6, ?O1, ?O2 in M.
  rewrite ?S1, ?S2, ?S3, ?S4, ?S5, ?S6, ?O1, ?O2 in N2.
  rewrite ?S1, ?S2, ?S3, ?S4, ?S5, ?S6, ?O1, ?O2.
  nra.
Qed.
End Phi.

Theorem process_min : forall ystar z0 : H,
  (forall u, f ystar <= f u) -> (forall t, ip (grad (y t)) z0 = 0) ->
  forall N, f (y N) - f ystar <=
    (f (y 0%nat) - f ystar + / 2 * ip (sub ystar z0) (sub ystar z0))
     * exp (- (INR N - 2 * INR k - / 2) / Theta P).
Proof.
  intros ystar z0 Hmin Oz0 N.
  set (th := theta P vs). assert (Hth : forall t, 0 <= th t <= 1) by (apply theta_range; auto using vs_range).
  assert (R := process_rate (Phi ystar z0 th) (Phi_pos ystar z0 Hmin th)).
  assert (R1 := R ltac:(intros t x Hx ->; apply (Phi_step ystar z0 Oz0 th Hth)) N).
  unfold Phi at 2 in R1. simpl z in R1. apply Rle_trans with (2 := R1).
  unfold Phi. assert (B1 := ip_pos _ (sub ystar (z z0 th N))). lra.
Qed.
(* A property W t x, to be read as "x bounds an admissible potential gamma_t",
   that is preserved by Lemma step for every choice of theta in [0,1] *)
Definition potential (W : nat -> R -> Prop) : Prop :=
  (forall t x th, 0 <= th <= 1 -> W t x ->
     W (S t) ((1 - th) * x + / 2 * (th * th) * G t - (f (y t) - f (y (S t))))) /\
  (forall t x x', W t x -> x <= x' -> W t x') /\
  (forall t x, W t x -> 0 <= x).

(* Every rate that holds for all potentials holds for f(y_N) - min f *)
Theorem potential_transfer : forall ystar z0 : H,
  (forall u, f ystar <= f u) -> (forall t, ip (grad (y t)) z0 = 0) ->
  forall N c, (forall W x, potential W -> W 0%nat x -> W N (x * c)) ->
  f (y N) - f ystar <=
    (f (y 0%nat) - f ystar + / 2 * ip (sub ystar z0) (sub ystar z0)) * c.
Proof.
  intros ystar z0 Hmin Oz0 N c Rate.
  set (W := fun t x => exists z : H, (forall s, (t <= s)%nat -> ip (grad (y s)) z = 0) /\
     f (y t) - f ystar + / 2 * ip (sub ystar z) (sub ystar z) <= x).
  assert (R1 : W N ((f (y 0%nat) - f ystar + / 2 * ip (sub ystar z0) (sub ystar z0)) * c)).
  { apply Rate; [split; [|split]|].
    - intros t x th Hth [z1 [Oz Hz]].
      exists (add (smul (1 - th) z1) (smul th (sub (y t) (grad (y t))))). split.
      + intros s Hs. ips. rewrite Oz, Oy, Ogg by lia. ring.
      + assert (Sc := strong_convexity f grad low (y t) ystar).
        assert (O1 := Oz t (le_n t)). assert (O2 := Oy t t (le_n t)).
        assert (N0 := ip_pos _ (sub z1 (y t))).
        assert (M : th * (f (y t) - f ystar + ip (grad (y t)) (sub ystar (y t))
           + / 2 * ip (sub ystar (y t)) (sub ystar (y t))) <= 0).
        { rewrite <- (Rmult_0_r th). apply Rmult_le_compat_l; lra. }
        assert (N2 : 0 <= th * (1 - th) * ip (sub z1 (y t)) (sub z1 (y t))).
        { apply Rmult_le_pos; [nra|exact N0]. }
        assert (Mx : (1 - th) * (f (y t) - f ystar + / 2 * ip (sub ystar z1) (sub ystar z1)) <= (1 - th) * x)
          by (apply Rmult_le_compat_l; lra).
        apply Rle_trans with ((1 - th) * (f (y t) - f ystar + / 2 * ip (sub ystar z1) (sub ystar z1))
           + / 2 * (th * th) * G t - (f (y t) - f (y (S t)))); [|lra].
        unfold G, g. clear Sc N0 Mx Hz. ipsin M. ipsin N2. ips.
        assert (S1 := ip_sym _ ystar (grad (y t))). assert (S2 := ip_sym _ (y t) (grad (y t))).
        assert (S3 := ip_sym _ z1 (grad (y t))). assert (S4 := ip_sym _ (y t) ystar).
        assert (S5 := ip_sym _ z1 ystar). assert (S6 := ip_sym _ z1 (y t)).
        rewrite ?S1, ?S2, ?S3, ?S4, ?S5, ?S6, ?O1, ?O2 in M.
        rewrite ?S1, ?S2, ?S3, ?S4, ?S5, ?S6, ?O1, ?O2 in N2.
        rewrite ?S1, ?S2, ?S3, ?S4, ?S5, ?S6, ?O1, ?O2.
        nra.
    - intros t x x' [z1 [Oz Hz]] L. exists z1. split; [exact Oz|lra].
    - intros t x [z1 [Oz Hz]]. assert (Q1 := Hmin (y t)). assert (Q2 := ip_pos _ (sub ystar z1)). lra.
    - exists z0. split; [intros; apply Oz0|]. lra. }
  destruct R1 as [z1 [_ Hz]]. assert (Q2 := ip_pos _ (sub ystar z1)). lra.
Qed.
End Process.

(* ------------------------------------------------------------------ *)
(* From differentiability and convexity to the first order inequalities *)
(* ------------------------------------------------------------------ *)

(* grad y represents the directional derivatives of f at y (this is weaker
   than Frechet differentiability) *)
Definition has_gradient {H : IPS} (f : H -> R) (grad : H -> H) : Prop :=
  forall y h, derivable_pt_lim (fun s => f (add y (smul s h))) 0 (ip (grad y) h).

Definition convex {H : IPS} (phi : H -> R) : Prop :=
  forall u v s, 0 <= s <= 1 ->
    phi (add (smul (1 - s) u) (smul s v)) <= (1 - s) * phi u + s * phi v.

Definition symmetric {H : IPS} (A : H -> H) : Prop :=
  forall u v, ip (A u) v = ip u (A v).

Lemma slope_le : forall (F : R -> R) l C K, derivable_pt_lim F 0 l ->
  (forall s, 0 < s < 1 -> F s - F 0 <= s * (C + s * K)) -> l <= C.
Proof.
  intros F l C K D E. destruct (Rle_dec l C) as [|N]; [assumption|exfalso].
  set (eps := (l - C) / 2). assert (Eps : 0 < eps) by (unfold eps; lra).
  destruct (D eps Eps) as [d Hd]. assert (Hd0 := cond_pos d).
  set (M := Rabs K + 1). assert (M1 : 0 < M) by (unfold M; assert (Z := Rabs_pos K); lra).
  set (s := Rmin (d / 2) (Rmin (/ 2) (eps / M))).
  assert (EM : 0 < eps / M) by (apply Rmult_lt_0_compat; [lra|apply Rinv_0_lt_compat; lra]).
  assert (s0 : 0 < s) by (unfold s; repeat apply Rmin_glb_lt; lra).
  assert (s1 : s <= d / 2) by apply Rmin_l.
  assert (s2 : s <= / 2) by (unfold s; eapply Rle_trans; [apply Rmin_r|apply Rmin_l]).
  assert (s3 : s <= eps / M) by (unfold s; eapply Rle_trans; [apply Rmin_r|apply Rmin_r]).
  assert (A : Rabs s < d) by (rewrite Rabs_right; lra).
  specialize (Hd s ltac:(lra) A). rewrite Rplus_0_l in Hd.
  specialize (E s ltac:(lra)). apply Rabs_def2 in Hd. destruct Hd as [_ Hd].
  assert (E2 : (F s - F 0) / s <= C + s * K).
  { apply Rmult_le_reg_l with s; [lra|]. replace (s * ((F s - F 0)/s)) with (F s - F 0) by (field; lra). exact E. }
  assert (E3 : s * K <= eps).
  { apply Rle_trans with (s * M).
    - apply Rmult_le_compat_l; [lra|]. unfold M. assert (Z := Rle_abs K). lra.
    - apply Rle_trans with (eps / M * M); [apply Rmult_le_compat_r; lra|right; field; lra]. }
  unfold eps in *. lra.
Qed.

Section FirstOrder.
Context {H : IPS}.
Variables (f : H -> R) (grad A : H -> H).
Hypothesis Df : has_gradient f grad.

Lemma line_point : forall (y z : H) s,
  add (smul (1 - s) y) (smul s z) = add y (smul s (sub z y)).
Proof. intros. apply vext. ips. ring. Qed.

Lemma line_point_0 : forall (y h : H), add y (smul 0 h) = y.
Proof. intros. apply vext. ips. ring. Qed.

Lemma lower_of_convex : convex (fun u => f u - / 2 * ip u u) -> lower_bound f grad.
Proof.
  intros C y z. unfold psi_of.
  assert (S := slope_le _ _ (f z - / 2 * ip z z - (f y - / 2 * ip y y) + ip y (sub z y))
     (/ 2 * ip (sub z y) (sub z y)) (Df y (sub z y))).
  assert (Q : ip (grad y) (sub z y) <= f z - / 2 * ip z z - (f y - / 2 * ip y y) + ip y (sub z y)).
  { apply S. intros s Hs. rewrite line_point_0. assert (E := C y z s ltac:(lra)). cbv beta in E.
    rewrite line_point in E. set (d := sub z y) in *.
    replace (ip (add y (smul s d)) (add y (smul s d))) with
      (ip y y + 2 * s * ip y d + s * s * ip d d) in E by (ips; rewrite (ip_sym _ d y); ring).
    lra. }
  apply Rle_ge. revert Q. ips. lra.
Qed.

Hypothesis Alin : linear A.
Hypothesis Asym : symmetric A.

Lemma upper_of_convex : convex (fun u => / 2 * ip u (A u) - f u) ->
  upper_bound f grad (fun u => sub (A u) u).
Proof.
  intros C y z. unfold psi_of. set (d := sub z y).
  assert (D2 : derivable_pt_lim (fun s => - f (add y (smul s d))) 0 (- ip (grad y) d)).
  { apply (derivable_pt_lim_opp (fun s => f (add y (smul s d)))). apply Df. }
  assert (S := slope_le _ _ (/ 2 * ip z (A z) - f z - (/ 2 * ip y (A y) - f y) - ip y (A d))
     (- / 2 * ip d (A d)) D2).
  assert (Z : z = add y d) by (unfold d; apply vext; ips; ring).
  assert (Q : - ip (grad y) d <= / 2 * ip z (A z) - f z - (/ 2 * ip y (A y) - f y) - ip y (A d)).
  { apply S. intros s Hs. rewrite line_point_0. assert (E := C y z s ltac:(lra)). cbv beta in E.
    rewrite line_point in E. fold d in E.
    rewrite (proj1 Alin), (proj2 Alin) in E.
    replace (ip (add y (smul s d)) (add (A y) (smul s (A d)))) with
      (ip y (A y) + 2 * s * ip y (A d) + s * s * ip d (A d)) in E.
    - lra.
    - ips. rewrite <- (Asym d y), (ip_sym _ (A d) y). ring. }
  assert (W : ip z (A z) = ip y (A y) + 2 * ip y (A d) + ip d (A d)).
  { rewrite Z at 1 2. rewrite (proj1 Alin). ips. rewrite <- (Asym d y), (ip_sym _ (A d) y). ring. }
  assert (W2 : ip z z = ip y y + 2 * ip y d + ip d d).
  { rewrite Z at 1 2. ips. rewrite (ip_sym _ d y). ring. }
  rewrite W in Q. rewrite W2.
  replace (ip (sub (grad y) y) d) with (ip (grad y) d - ip y d) by (ips; ring).
  replace (ip d (sub (A d) d)) with (ip d (A d) - ip d d) by (ips; ring).
  lra.
Qed.

Lemma shift_linear : linear (fun u => sub (A u) u).
Proof.
  destruct Alin as [L1 L2]. split; intros; [rewrite L1|rewrite L2]; apply vext; ips; ring.
Qed.
End FirstOrder.

(* ------------------------------------------------------------------ *)
(* Corollary gen                                                        *)
(* ------------------------------------------------------------------ *)

(* y_t minimizes f exactly over S_t = span { grad f(y_0),...,grad f(y_{t-1}) } *)
Definition subspace_method {H : IPS} (f : H -> R) (grad : H -> H) (y : nat -> H) : Prop :=
  forall t, span (fun j => grad (y j)) t (y t) /\
            forall u, span (fun j => grad (y j)) t u -> f (y t) <= f u.

(* Optimality conditions of the subspace problems *)
Definition galerkin {H : IPS} (grad : H -> H) (y : nat -> H) : Prop :=
  forall t, span (fun j => grad (y j)) t (y t) /\
            forall j, (j < t)%nat -> ip (grad (y t)) (grad (y j)) = 0.

Section Method.
Context {H : IPS}.
Variables (f : H -> R) (grad B : H -> H) (y : nat -> H).
Hypothesis Blin : linear B.
Hypothesis low : lower_bound f grad.
Hypothesis upp : upper_bound f grad B.

Lemma minimizer_galerkin : subspace_method f grad y -> galerkin grad y.
Proof.
  intros M t. destruct (M t) as [M1 M2]. split; [exact M1|]. intros j Hj.
  apply (line_min f grad B Blin upp). intro s. apply M2.
  apply span_add; [exact M1|]. apply span_smul.
  apply (span_gen (fun i => grad (y i)) t j Hj).
Qed.

Lemma galerkin_minimizer : galerkin grad y -> subspace_method f grad y.
Proof.
  intros M t. destruct (M t) as [M1 M2]. split; [exact M1|]. intros u Hu.
  apply (orth_min f grad low). rewrite ip_sym. apply (span_orth (fun j => grad (y j)) t).
  - unfold sub. apply span_add; [exact Hu|apply span_smul; exact M1].
  - intros j Hj. rewrite ip_sym. apply M2; exact Hj.
Qed.

Lemma galerkin_start : galerkin grad y -> y 0%nat = zero.
Proof. intro M. destruct (M 0%nat) as [[c E] _]. exact E. Qed.

Lemma galerkin_orth : galerkin grad y -> forall t j, (j <= t)%nat -> ip (grad (y t)) (y j) = 0.
Proof.
  intros M t j L. rewrite ip_sym. destruct (M j) as [E _].
  apply (span_orth _ _ _ _ E). intros i Hi. rewrite ip_sym. apply (proj2 (M t)). lia.
Qed.

Variables (e : nat -> H) (k : nat) (P : R).
Hypothesis HP : 1 <= P.
Hypothesis He : orthonormal e k.
Hypothesis Hout : forall u, (forall i, (i < k)%nat -> ip (e i) u = 0) ->
  ip u (B u) <= (P - 1) * ip u u.
Variable ystar : H.
Hypothesis Hmin : forall u, f ystar <= f u.

Theorem gen_first_order : galerkin grad y -> forall N,
  f (y N) - f ystar <=
    (f zero - f ystar + / 2 * ip ystar ystar) * exp (- (INR N - 2 * INR k - / 2) / Theta P)
  /\
  f (y N) - f ystar <=
    2 * (f zero - f ystar) * exp (- (INR N - 2 * INR k - / 2) / Theta P).
Proof.
  intros M N. assert (Z := galerkin_start M).
  assert (R := process_min f grad B Blin low upp e k P HP He Hout y
    (fun t j Hj => proj2 (M t) j Hj) (galerkin_orth M) ystar zero Hmin
    (fun t => ip_zero_r _) N).
  rewrite Z in R.
  replace (ip (sub ystar zero) (sub ystar zero)) with (ip ystar ystar) in R by (ips; ring).
  split; [exact R|]. apply Rle_trans with (1 := R).
  apply Rmult_le_compat_r; [apply Rlt_le, exp_pos|].
  assert (S := strong_convexity f grad low ystar zero).
  assert (G0 : ip (grad ystar) (sub zero ystar) = 0).
  { apply (line_min f grad B Blin upp). intro s. apply Hmin. }
  rewrite G0 in S. revert S. ips. lra.
Qed.

Theorem gen_first_order_sqrt : galerkin grad y -> forall N,
  f (y N) - f ystar <=
    2 * (f zero - f ystar) * exp (- (INR N - 2 * INR k - / 2) / (sqrt (P / 2) + 1 / 2)).
Proof.
  intros M N. assert (D := Hmin zero). destruct (Theta_eq P HP) as [_ T1].
  assert (T2 := Theta_le P HP). set (T' := sqrt (P/2) + 1/2) in *.
  assert (I : 0 < / T') by (apply Rinv_0_lt_compat; lra).
  destruct (Rle_dec 0 (INR N - 2 * INR k - / 2)) as [L|L].
  - apply Rle_trans with (1 := proj2 (gen_first_order M N)).
    apply Rmult_le_compat_l; [lra|].
    assert (LE : - (INR N - 2*INR k - /2) / Theta P <= - (INR N - 2*INR k - /2) / T').
    { unfold Rdiv. rewrite !Ropp_mult_distr_l_reverse. apply Ropp_le_contravar.
      apply Rmult_le_compat_l; [exact L|]. apply Rinv_le_contravar; lra. }
    destruct (Rle_lt_or_eq_dec _ _ LE) as [LT|EQ].
    + apply Rlt_le, exp_increasing. exact LT.
    + rewrite EQ. lra.
  - assert (Mz := proj2 (galerkin_minimizer M N) zero (span_zero _ _)).
    assert (X : 1 <= exp (- (INR N - 2*INR k - /2) / T')).
    { assert (Q := exp_ineq1_le (- (INR N - 2*INR k - /2) / T')).
      assert (0 <= - (INR N - 2*INR k - /2) / T') by (apply Rmult_le_pos; lra). lra. }
    nra.
Qed.
End Method.

(* The two first order inequalities imply that grad is the gradient *)
Lemma bounds_gradient : forall (H : IPS) (f : H -> R) (grad B : H -> H),
  linear B -> lower_bound f grad -> upper_bound f grad B -> has_gradient f grad.
Proof.
  intros H f grad B Bl low upp y h eps Heps.
  set (M := / 2 * (ip h h + Rabs (ip h (B h))) + 1).
  assert (M1 : 0 < M).
  { unfold M. assert (Z1 := ip_pos _ h). assert (Z2 := Rabs_pos (ip h (B h))). lra. }
  assert (Dp : 0 < eps / M) by (apply Rmult_lt_0_compat; [lra|apply Rinv_0_lt_compat; lra]).
  exists (mkposreal _ Dp). intros s Hs Hd. simpl in Hd. rewrite Rplus_0_l, (line_point_0 y h).
  assert (L := strong_convexity f grad low y (add y (smul s h))).
  assert (U := upp y (add y (smul s h))).
  assert (X : sub (add y (smul s h)) y = smul s h) by (apply vext; ips; ring).
  rewrite X in L, U. rewrite (proj2 Bl) in U. unfold psi_of in U. ipsin L. ipsin U.
  rewrite (ip_sym _ h y) in U.
  set (q := f (add y (smul s h)) - f y - s * ip (grad y) h).
  assert (Q1 : 0 <= q) by (unfold q; assert (Z := ip_pos _ h); assert (Z2 := Rle_0_sqr s); unfold Rsqr in Z2; nra).
  assert (Q2 : q <= s * s * M).
  { assert (Z2 := Rle_abs (ip h (B h))). assert (Z3 := Rle_0_sqr s). unfold Rsqr in Z3.
    assert (s * s * (/ 2 * (ip h h + ip h (B h))) <= s * s * M) by (apply Rmult_le_compat_l; unfold M; lra).
    unfold q. lra. }
  replace ((f (add y (smul s h)) - f y) / s - ip (grad y) h) with (q / s) by (unfold q; field; exact Hs).
  unfold Rdiv. rewrite Rabs_mult, Rabs_inv, (Rabs_right q) by lra.
  assert (As : 0 < Rabs s) by (apply Rabs_pos_lt; exact Hs).
  apply Rle_lt_trans with (Rabs s * M).
  - apply Rmult_le_reg_r with (Rabs s); [exact As|].
    replace (q * / Rabs s * Rabs s) with q by (field; lra).
    replace (Rabs s * M * Rabs s) with (Rabs s * Rabs s * M) by ring.
    rewrite <- Rabs_mult, (Rabs_right (s*s)) by (apply Rle_ge, Rle_0_sqr). exact Q2.
  - apply Rmult_lt_compat_r with (r := M) in Hd; [|exact M1].
    replace (eps / M * M) with eps in Hd by (field; lra). exact Hd.
Qed.

(* The statement of the paper: f differentiable, f - 1/2|.|^2 and
   1/2<.,A.> - f convex, A self-adjoint, A >= I, exact minimization. *)
Theorem corollary_gen :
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
  forall N : nat,
    f (y N) - f ystar <=
      (f zero - f ystar + / 2 * ip ystar ystar) * exp (- (INR N - 2 * INR k - / 2) / Theta P)
    /\ f (y N) - f ystar <=
      2 * (f zero - f ystar) * exp (- (INR N - 2 * INR k - / 2) / Theta P)
    /\ f (y N) - f ystar <=
      2 * (f zero - f ystar) * exp (- (INR N - 2 * INR k - / 2) / (sqrt (P / 2) + 1 / 2)).
Proof.
  intros H f grad A e k P y ystar Df Al As _ C1 C2 He Hout HP M Hmin N.
  assert (low := lower_of_convex f grad Df C1).
  assert (upp := upper_of_convex f grad A Df Al As C2).
  assert (Bl := shift_linear A Al).
  assert (Ho : forall u, (forall i, (i < k)%nat -> ip (e i) u = 0) ->
     ip u (sub (A u) u) <= (P - 1) * ip u u).
  { intros u Hu. assert (Q := Hout u Hu). ips. lra. }
  assert (Ga := minimizer_galerkin f grad _ y Bl upp M).
  destruct (gen_first_order f grad _ y Bl low upp e k P HP He Ho ystar Hmin Ga N) as [R1 R2].
  split; [exact R1|]. split; [exact R2|].
  exact (gen_first_order_sqrt f grad _ y Bl low upp e k P HP He Ho ystar Hmin Ga N).
Qed.

(* If e_0..e_{n-1} is an orthonormal basis of eigenvectors with eigenvalues
   lam i <= P for i >= k, the hypothesis on the complement of the first k
   eigenvectors holds; so P = lambda_{k+1}(A) is admissible. *)
Lemma eigenbasis_outliers : forall (H : IPS) (A : H -> H) (e : nat -> H) (lam : nat -> R) n k P,
  linear A -> orthonormal e n -> (k <= n)%nat ->
  (forall u, u = lincomb (fun i => ip (e i) u) e n) ->
  (forall i, (i < n)%nat -> A (e i) = smul (lam i) (e i)) ->
  (forall i, (k <= i < n)%nat -> lam i <= P) ->
  forall u, (forall i, (i < k)%nat -> ip (e i) u = 0) -> ip u (A u) <= P * ip u u.
Proof.
  intros H A e lam n k P [A1 A2] O Kn Full Eig Hl u Hu.
  assert (A0 : A zero = zero).
  { assert (Z : @zero H = smul 0 zero) by (apply vext; ips; ring).
    rewrite Z, A2. apply vext. ips. ring. }
  assert (Q : forall m c w, (m <= n)%nat ->
     ip (A (lincomb c e m)) w = rsum (fun i => c i * lam i * ip (e i) w) m).
  { induction m; intros c w L; simpl; [rewrite A0; apply ip_zero_l|].
    rewrite A1, A2, Eig by lia. ips. rewrite IHm by lia. ring. }
  set (c := fun i => ip (e i) u) in *.
  assert (E1 : ip u (A u) = rsum (fun i => c i * lam i * c i) n).
  { rewrite ip_sym. rewrite (Full u) at 1. fold c. rewrite Q by lia. reflexivity. }
  assert (E2 : ip u u = rsum (fun i => c i * c i) n).
  { rewrite (Full u) at 1. fold c. rewrite ip_lincomb. reflexivity. }
  rewrite E1, E2, <- rsum_scal. apply rsum_le. intros i Hi.
  destruct (Nat.lt_ge_cases i k) as [L|L].
  - unfold c. rewrite (Hu i L). lra.
  - assert (Q1 := Hl i (conj L Hi)). assert (Z := Rle_0_sqr (c i)). unfold Rsqr in Z. nra.
Qed.

(* ------------------------------------------------------------------ *)
(* The infimum over P: P may be the (k+1)st max-min value even if it is *)
(* not attained by a k-dimensional subspace                             *)
(* ------------------------------------------------------------------ *)
Lemma rate_limit : forall x c m P, 1 <= P -> 0 <= c ->
  (forall eps, 0 < eps -> x <= c * exp (- m / Theta (P + eps))) -> x <= c * exp (- m / Theta P).
Proof.
  intros x c m P HP Hc E. destruct (Theta_eq P HP) as [_ T1].
  assert (Ct : continuity_pt (fun eps => c * exp (- m / Theta (P + eps))) 0).
  { unfold Theta. apply derivable_continuous_pt.
    assert (Pos : 0 < 1 + 8 * (P + 0)) by lra.
    assert (Nz : (1 + sqrt (1 + 8 * (P + 0))) / 4 <> 0).
    { assert (Z := sqrt_pos (1 + 8*(P+0))). lra. }
    eexists. unfold derivable_pt_abs. eapply derivable_pt_lim_scal.
    apply (derivable_pt_lim_comp (fun eps => - m / ((1 + sqrt (1 + 8 * (P + eps))) / 4)) exp);
      [|apply derivable_pt_lim_exp].
    apply (derivable_pt_lim_div (fun _ => - m) (fun eps => (1 + sqrt (1 + 8 * (P + eps))) / 4));
      [apply derivable_pt_lim_const| |exact Nz].
    apply (derivable_pt_lim_div (fun eps => 1 + sqrt (1 + 8 * (P + eps))) (fun _ => 4));
      [|apply derivable_pt_lim_const|lra].
    apply (derivable_pt_lim_plus (fun _ => 1) (fun eps => sqrt (1 + 8 * (P + eps))));
      [apply derivable_pt_lim_const|].
    apply (derivable_pt_lim_comp (fun eps => 1 + 8 * (P + eps)) sqrt);
      [|apply derivable_pt_lim_sqrt; exact Pos].
    apply (derivable_pt_lim_plus (fun _ => 1) (fun eps => 8 * (P + eps)));
      [apply derivable_pt_lim_const|].
    apply (derivable_pt_lim_scal (fun eps => P + eps)).
    apply (derivable_pt_lim_plus (fun _ => P) (fun eps => eps));
      [apply derivable_pt_lim_const|apply derivable_pt_lim_id]. }
  destruct (Rle_dec x (c * exp (- m / Theta P))) as [|N]; [assumption|exfalso].
  set (d := x - c * exp (- m / Theta P)). assert (D0 : 0 < d) by (unfold d; lra).
  destruct (Ct d D0) as [al [Al1 Al2]]. simpl in Al2. unfold R_dist in Al2.
  specialize (Al2 (al / 2)). rewrite Rplus_0_r in Al2.
  assert (B0 : Rabs (c * exp (- m / Theta (P + al/2)) - c * exp (- m / Theta P)) < d).
  { apply Al2. split; [split; [exact I|lra]|]. rewrite Rminus_0_r, Rabs_right; lra. }
  apply Rabs_def2 in B0. specialize (E (al/2) ltac:(lra)). unfold d in B0. lra.
Qed.

Theorem corollary_gen_maxmin :
  forall (H : IPS) (f : H -> R) (grad A : H -> H) (k : nat) (P : R) (y : nat -> H) (ystar : H),
  has_gradient f grad ->
  linear A -> symmetric A -> (forall u, ip u u <= ip u (A u)) ->
  convex (fun u => f u - / 2 * ip u u) ->
  convex (fun u => / 2 * ip u (A u) - f u) ->
  (forall eps, 0 < eps -> exists e, orthonormal e k /\
     forall u, (forall i, (i < k)%nat -> ip (e i) u = 0) -> ip u (A u) <= (P + eps) * ip u u) ->
  1 <= P ->
  subspace_method f grad y ->
  (forall u, f ystar <= f u) ->
  forall N : nat,
    f (y N) - f ystar <=
      2 * (f zero - f ystar) * exp (- (INR N - 2 * INR k - / 2) / Theta P).
Proof.
  intros H f grad A k P y ystar Df Al As Age C1 C2 Hout HP M Hmin N.
  apply rate_limit; [exact HP|specialize (Hmin zero); lra|].
  intros eps Heps. destruct (Hout eps Heps) as [e [He Ho]].
  exact (proj1 (proj2 (corollary_gen H f grad A e k (P + eps) y ystar Df Al As Age C1 C2 He Ho
    ltac:(lra) M Hmin N))).
Qed.

Print Assumptions corollary_gen.
Print Assumptions corollary_gen_maxmin.
