import DuplicateLaw
namespace Envelope
namespace Copies
variable {H : Row} {w : Word} {x b c k L D : Nat}

def Spread (H : Row) (w : Word) (L D : Nat) :=
  ∀ c, Common H w c → ∀ x ∈ w, L ≤ dist H x c ∧ dist H x c ≤ D

theorem shortfall (m : x ∈ w) (adv : dist H x c < dist H x b)
    (bound : ∀ y ∈ w, gain H c b y ≤ k) :
    cost H w c + 1 ≤ cost H w b + (w.length-1)*k := by
  induction w with
  | nil => contradiction
  | cons y w ih =>
    have tail : ∀ z ∈ w, gain H c b z ≤ k :=
      fun _ h => bound _ (List.mem_cons_of_mem _ h)
    rw [List.length_cons,Nat.add_sub_cancel]
    rcases List.mem_cons.mp m with rfl|a
    · have z := aggregate (fun _ h => h) tail
      simp only [cost,List.map_cons,List.sum_cons] at z ⊢
      omega
    have z := ih a tail
    have g := bound y (by simp)
    have t := List.length_pos_of_mem a
    have e : (w.length-1)*k+k=w.length*k := by
      rw [← Nat.succ_mul,show (w.length-1).succ=w.length by omega]
    unfold gain at g
    simp only [cost,List.map_cons,List.sum_cons] at z ⊢
    omega

theorem ceiling (p : Picks H w b) (f : Spread H w L D) (sw : Switch H w b k) :
    Switch H w b ((w.length-1)*(D-L)) := by
  obtain ⟨_,⟨c,h,x,m,g,_⟩,_⟩ := (threshold p).mp sw
  have a := ((pick p.1).mp p).1
  have lim := shortfall (k:=D-L) m (by unfold gain at g;omega : dist H x c < dist H x b) (by
    intro y t
    have := f c h y t
    have := f b a y t
    unfold gain
    omega)
  apply (concentrate p).mpr
  refine ⟨x,m,(repeatPrice p m).mpr ⟨c,h,?_⟩⟩
  have up := Nat.mul_le_mul_left ((w.length-1)*(D-L)) g
  rw [Nat.mul_one] at up
  unfold need
  split <;> omega

theorem positiveDistances {I : Nat → Prop} (a : UnitRows I H) (l : 2 ≤ w.length)
    (f : Arms.Free H w) (h : Common H w c) (m : x ∈ w) : 1 ≤ dist H x c := by
  have ne := Arms.offWord f l (realize h)
  by_cases z : dist H x c = 0
  · have eq := a.zero x c (z ▸ (shortest (h x m)).1)
    exact False.elim (ne (eq ▸ m))
  omega

theorem reducedCeiling {I : Nat → Prop} (a : UnitRows I H)
    (f : Arms.Free H w) (p : Picks H w b) (bound : Spread H w 0 D)
    (sw : Switch H w b k) : Switch H w b ((w.length-1)*(D-1)) :=
  ceiling p (fun c h x m => ⟨positiveDistances a p.1 f h m,(bound c h x m).2⟩) sw

#print axioms ceiling
#print axioms reducedCeiling
end Copies
end Envelope
