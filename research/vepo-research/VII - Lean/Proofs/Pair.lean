import CheckGrid
import Observer
namespace Grid
open Envelope

def pair (a b x : Nat) := x=a ∨ x=b

/-- Feasible rows covering all common destinations at least as cheaply as
    each pair of actual path lengths. Shortest common columns suffice. -/
structure Models (H : Row) (L : List Pt) (a b : Nat) : Prop where
  sound : ∀ z ∈ L, H a z.name z.u ∧ H b z.name z.v
  cover : ∀ c i j, H a c i → H b c j → ∃ z ∈ L, z.name=c ∧ z.u ≤ i ∧ z.v ≤ j

variable {H G : Row} {L M : List Pt} {a b c n D B : Nat} {w : Word} {z : Pt}

theorem pathOfSum (s : Sum H w c n) {x} (m : x ∈ w) : ∃ d, H x c d := by
  induction w generalizing n with
  | nil => cases m
  | cons y ys ih =>
    obtain ⟨_,_,p,q,_⟩ := s
    rcases List.mem_cons.mp m with rfl|t
    · exact ⟨_,p⟩
    · exact ih q t

theorem realize (ne : a ≠ b) (o : Over (pair a b) w) (pa : H a z.name z.u)
    (pb : H b z.name z.v) : Sum H w z.name (cost (w.count a) (w.count b) z) := by
  induction w with
  | nil => simp [Envelope.Sum,cost]
  | cons x xs ih =>
    have t := ih (fun i m => o i (by simp [m]))
    rcases o x (by simp) with rfl|rfl
    · exact ⟨_,_,pa,t,by simp [cost,ne,Nat.mul_add]; omega⟩
    · exact ⟨_,_,pb,t,by simp [cost,Ne.symm ne,Nat.mul_add]; omega⟩

theorem cheaper (ne : a ≠ b) (o : Over (pair a b) w) (s : Sum H w c n)
    (pa : ∀ k, H a c k → z.u ≤ k) (pb : ∀ k, H b c k → z.v ≤ k) :
    cost (w.count a) (w.count b) z ≤ n := by
  induction w generalizing n with
  | nil => simp [cost]
  | cons x xs ih =>
    obtain ⟨_,_,p,q,t⟩ := s
    have u := ih (fun i m => o i (by simp [m])) q
    unfold cost at *
    rcases o x (by simp) with rfl|rfl
    · have := pa _ p
      simp [ne,Nat.mul_add]; omega
    · have := pb _ p
      simp [Ne.symm ne,Nat.mul_add]; omega

theorem image (ne : a ≠ b) (o : Over (pair a b) w) (ma : a ∈ w) (mb : b ∈ w)
    (model : Models H L a b) (s : Sum H w c n) :
    ∃ z ∈ L, z.name=c ∧ cost (w.count a) (w.count b) z ≤ n := by
  obtain ⟨i,pi,li⟩ := least (pathOfSum s ma)
  obtain ⟨j,pj,lj⟩ := least (pathOfSum s mb)
  obtain ⟨z,m,e,u,v⟩ := model.cover c i j pi pj
  exact ⟨z,m,e,cheaper ne o s (fun _ h => Nat.le_trans u (li _ h))
    (fun _ h => Nat.le_trans v (lj _ h))⟩

theorem bridge (ne : a ≠ b) (o : Over (pair a b) w) (ma : a ∈ w) (mb : b ∈ w)
    (model : Models H L a b) :
    Best H w c n ↔ answer L (w.count a) (w.count b) c n := by
  have feasible := fun t m => realize ne o (model.sound t m).1 (model.sound t m).2
  constructor
  · intro win
    obtain ⟨t,m,e,h⟩ := image ne o ma mb model win.1
    have := win.2 _ _ (feasible t m)
    unfold Before at this
    have eq : cost (w.count a) (w.count b) t = n := by omega
    refine ⟨t,⟨m,fun j mj => ?_⟩,e,eq⟩
    unfold beats
    rw [e,eq]
    exact win.2 _ _ (feasible _ mj)
  · rintro ⟨t,⟨m,lo⟩,rfl,rfl⟩
    refine ⟨feasible _ m,fun j k s => ?_⟩
    obtain ⟨i,mi,e,h⟩ := image ne o ma mb model s
    have := lo _ mi
    unfold beats Before at this
    unfold Before
    omega

theorem homogeneous (r : UnitRows (pair a b) H) {i} (vi : pair a b i)
    (o : Over (fun x => x=i) w) (mi : i ∈ w) : Best H w i 0 := by
  have zero : ∀ v : Word, Over (fun x => x=i) v → Sum H v i 0 := by
    intro v
    induction v with
    | nil => exact fun _ => rfl
    | cons x xs ih =>
      intro h
      have e := h x (by simp)
      subst x
      exact ⟨_,_,r.refl _ vi,ih (fun j m => h j (by simp [m])),rfl⟩
  refine ⟨zero _ o,fun d k s => ?_⟩
  cases w with
  | nil => cases mi
  | cons x xs =>
    obtain ⟨u,v,p,q,t⟩ := s
    by_cases z : u=0
    · subst u
      have := r.zero _ _ p
      have := o x (by simp)
      unfold Before; omega
    · left; omega

theorem monoExact (r : UnitRows (pair a b) H) (s : UnitRows (pair a b) G)
    {i} (vi : pair a b i) (o : Over (fun x => x=i) w) (mi : i ∈ w) : Exact H G w := by
  have h := homogeneous r vi o mi
  have g := homogeneous s vi o mi
  intro d k
  constructor
  · intro t
    obtain ⟨rfl,rfl⟩ := unique t h
    exact g
  · intro t
    obtain ⟨rfl,rfl⟩ := unique t g
    exact h

theorem pairPure (ne : a ≠ b) (r : UnitRows (pair a b) H) (s : UnitRows (pair a b) G)
    (f : Models H L a b) (g : Models G M a b) :
    Pure (pair a b) H G ↔ ∀ p q, Pos p q → Same L M p q := by
  constructor
  · rintro pure p q ⟨hp,hq⟩ i k
    let v := List.replicate p a ++ List.replicate q b
    have o : Over (pair a b) v := by simp [v,Over,pair,List.mem_replicate]; grind
    have ma : a ∈ v := by simp [v,List.mem_replicate]; omega
    have mb : b ∈ v := by simp [v,List.mem_replicate]; omega
    have len : 2 ≤ v.length := by simp [v]; omega
    have h := (bridge (c:=i) (n:=k) ne o ma mb f).symm.trans
      ((pure v o len i k).trans (bridge ne o ma mb g))
    simpa [v,List.count_replicate,ne,Ne.symm ne] using h
  · intro h v o len
    have occ : a ∈ v ∨ b ∈ v := by
      cases v with
      | nil => simp at len
      | cons x xs =>
        rcases o x (by simp) with rfl|rfl <;> simp
    by_cases ma : a ∈ v
    · by_cases mb : b ∈ v
      · intro i k
        rw [bridge ne o ma mb f,bridge ne o ma mb g]
        exact h _ _ ⟨List.count_pos_iff.mpr ma,List.count_pos_iff.mpr mb⟩ i k
      · apply monoExact r s (Or.inl rfl) _ ma
        intro x m
        exact (o x m).resolve_right (fun e => mb (e ▸ m))
    · apply monoExact r s (Or.inr rfl) _ (occ.resolve_left ma)
      intro x m
      exact (o x m).resolve_left (fun e => ma (e ▸ m))

theorem decideHistory (ne : a ≠ b) (rh : Bound (pair a b) H B) (rg : Bound (pair a b) G B)
    (r : UnitRows (pair a b) H) (s : UnitRows (pair a b) G)
    (f : Models H L a b) (g : Models G M a b) (l : box D L) (m : box D M) :
    check D L M = true ↔ Substitutable (pair a b) H G := by
  rw [full rh rg r s,pairPure ne r s f g,check_exact l m]

#print axioms bridge
#print axioms pairPure
#print axioms decideHistory
end Grid
