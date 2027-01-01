import BagCuts
namespace Resident
variable {R : Type} {n k : Nat} {A : Fin n → Bag R}
  {fit : Bag R → Prop} {c : Nat → Nat} {B : Nat → Bag R}

/-- First use before the right cut and last use at or after the left cut.
    Repeated cuts retain the rows crossing that gap. -/
def live (A : Fin n → Bag R) (a b : Nat) : Bag R := fun r =>
  (∃ q, q.val < b ∧ A q r) ∧ ∃ p, a ≤ p.val ∧ A p r

def bags (A : Fin n → Bag R) (c : Nat → Nat) (i : Nat) := live A (c i) (c (i+1))

theorem narrow {a b u v : Nat} (s : a ≤ u) (e : v ≤ b) :
    ∀ r, live A u v r → live A a b r := by
  rintro r ⟨⟨q,l,h⟩,p,g,w⟩
  exact ⟨⟨q,by omega,h⟩,p,by omega,w⟩

theorem interval (h : Cuts n k c) : Convex k (bags A c) := by
  rintro i j l ij jl lk r ⟨⟨q,a,b⟩,_⟩ ⟨_,p,d,e⟩
  have := h.2.2 (i+1) (j+1) (by omega) (by omega)
  have := h.2.2 j l jl (by omega)
  exact ⟨⟨q,by omega,b⟩,p,by omega,e⟩

theorem mandatory {t : Fin n → Nat} (h : Index k t) (m : Match t c k)
    (v : Convex k B) (p : ∀ q r, A q r → B (t q) r) :
    ∀ i, i < k → ∀ r, bags A c i r → B i r := by
  rintro i l r ⟨⟨q,x,a⟩,u,y,b⟩
  have g := (m (i+1) l q).mp x
  have e := mt (m i (by omega) u).mpr (Nat.not_lt.mpr y)
  exact v (t q) i (t u) (by omega) (by omega) (h.1 u) r (p q r a) (p u r b)

theorem realizes (h : Cuts n k c) : Places (· ≤ ·) A k (bags A c) := by
  obtain ⟨t,⟨b,o⟩,m⟩ := fromCuts h
  refine ⟨t,b,o,fun q r a => ⟨⟨q,(m _ (b q) q).mpr (by omega),a⟩,q,?_,a⟩⟩
  exact Nat.le_of_not_gt (mt (m (t q) (Nat.le_of_lt (b q)) q).mp (by omega))

theorem fixedLaw (down : Closed fit) : Schedule (· ≤ ·) A fit k ↔
    ∃ c, Cuts n k c ∧ ∀ i, i < k → fit (bags A c i) := by
  constructor
  · rintro ⟨B,v,f,t,b,o,p⟩
    obtain ⟨c,h,m⟩ := fromIndex (t:=t) (k:=k) ⟨b,o⟩
    exact ⟨c,h,fun i l => down _ _ (mandatory ⟨b,o⟩ m v p i l) (f i l)⟩
  · rintro ⟨c,h,f⟩
    exact ⟨_,interval h,f,realizes h⟩

/-- The ability to drop rows is exactly what allows the minimum bags to
    replace arbitrary inventories uniformly, already for one query. -/
theorem downward :
    Closed fit ↔ ∀ A : Fin 1 → Bag R, Schedule (· ≤ ·) A fit 1 → fit (A 0) := by
  constructor
  · rintro d A ⟨B,_,f,t,h,_,a⟩
    exact d _ _ (a 0) (f _ (h 0))
  · intro s x y inc ok
    exact s (fun _ => x) ⟨fun _ => y,fun _ _ _ _ _ _ _ h _ => h,fun _ _ => ok,
      fun _ => 0,fun _ => Nat.zero_lt_one,fun _ _ _ => Nat.le_refl _,fun _ => inc⟩

#print axioms mandatory
#print axioms fixedLaw
#print axioms downward
end Resident
