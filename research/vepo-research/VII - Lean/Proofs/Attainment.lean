import Enriched
namespace Groups

theorem carried {t i y h} (p : Reach t) (hy : h≤y) (w : h<i+2)
    (a : y≤u t (i+1)) (extra : h=0 ∨ 2≤i+1 ∧ y+(i+2)*(i+2)≤u t (i+1)) :
    Pack t (i+2) y h ∧ (i+2)*y+h≤(i+2)*u t (i+1) := by
  rcases extra with rfl|⟨l,v⟩
  · exact ⟨plain p a, Nat.mul_le_mul_left _ a⟩
  have z : y+1 ≤ u t (i+1) := by
    have : 0<(i+2)*(i+2) := Nat.mul_pos (by omega) (by omega)
    omega
  have d := Nat.mul_le_mul_left (i+2) z
  rw [Nat.mul_add,Nat.mul_one] at d
  have m : (i+2)*y+h≤(i+2)*u t (i+1) := by omega
  exact ⟨p (i+1) y h hy w a (Nat.le_trans m (leaves _ _)) (.inr ⟨l,.inl v⟩),m⟩

theorem splitMax {t i y h} (p : Reach t) (hy : h≤y) (w : h<i+2)
    (a : y≤u t (i+1)) (extra : h=0 ∨ 2≤i+1 ∧ y+(i+2)*(i+2)≤u t (i+1))
    (m : (i+2)*(y+u t i)+h ≤ 2^(t+1)) : Pack (t+1) (i+2) (y+u t i) h := by
  obtain ⟨s,sm⟩ := carried p hy w a extra
  have room : (i+2)*y+h≤2^t := Nat.le_trans sm (leaves _ _)
  let e := (i+2)*y+h+u t i-2^t
  have b : e≤u t i := by unfold e; omega
  have r : Pack t (i+1) (u t i) e := by
    by_cases d : e=0
    · rw [d]; exact plain p (Nat.le_refl _)
    have tr : trigger t i := by unfold trigger; unfold e at d; omega
    apply promoted p tr (by omega) b
    rw [Nat.mul_add,Nat.succ_mul (i+1) (u t i), Nat.pow_succ] at m
    unfold e at *
    omega
  exact step hy b rfl s r (by change (i+2)*y+h+(u t i-e)≤2^t; unfold e; omega)

theorem build {t i g h} (p : Reach t) (a : h≤g) (w : h<i+2)
    (n : g≤u (t+1) (i+1)) (m : (i+2)*g+h≤2^(t+1))
    (extra : h=0 ∨ 2≤i+1 ∧ g+(i+2)*(i+2)≤u t (i+1)+u t i) :
    Pack (t+1) (i+2) g h := by
  by_cases large : u t i+h≤g
  · let y := g-u t i
    have h1 : h≤y := by unfold y; omega
    have h2 : y≤u t (i+1) := by have := forkBound t i; unfold y; omega
    have h3 : h=0 ∨ 2≤i+1 ∧ y+(i+2)*(i+2)≤u t (i+1) := by unfold y; omega
    rw [show g=y+u t i by unfold y; omega] at m ⊢
    exact splitMax p h1 w h2 h3 m
  by_cases z : h=0
  · subst h
    have r := plain p (by omega : g≤u t i)
    have l := plain p (by omega : 0≤u t (i+1))
    have v := Nat.le_trans (Nat.mul_le_mul_right (u t i) (show 1≤i+1 by omega)) (leaves t i)
    refine step (y:=0) (x:=g) (e:=0) (by omega) (by omega) (by omega) l r ?_
    simp at v ⊢
    omega
  obtain ⟨b,c⟩ := extra.resolve_left z
  cases i with
  | zero => omega
  | succ i => exact shallow p a (by omega) w c (by omega)

theorem attainable (t : Nat) : Reach t := by
  induction t using Nat.strongRecOn with
  | ind t ih =>
    intro i g h a w n m d
    cases i with
    | zero => exact base a (.inr ⟨rfl,by omega⟩) m
    | succ i =>
      cases t with
      | zero =>
        rw [u] at n
        exact base a (.inl (by omega)) m
      | succ t =>
        have next := build (i:=i) (ih t (by omega)) a w n m
        rcases d with z|⟨l,b|⟨rfl,tr⟩⟩
        · exact next (.inl z)
        · exact next (.inr ⟨l,Nat.le_trans b (forkBound _ _)⟩)
        · by_cases z : h=0
          · exact next (.inl z)
          by_cases ok : u (t+1) (i+1)+(i+2)*(i+2)≤u t (i+1)+u t i
          · exact next (.inr ⟨l,ok⟩)
          have low : t+1≤12 := Nat.le_of_not_gt (fun e => ok (slack t i e tr))
          have prev : Earlier (t+1) := fun s _ _ e f => plain (ih s e) f
          exact initial prev low tr (Nat.lt_of_not_ge ok) (by omega) m
#print axioms attainable
end Groups
