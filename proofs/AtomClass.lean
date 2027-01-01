import GatePrint
namespace Envelope
namespace HistoryAtom
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q : Word → Prop} {F f D : Nat → Nat} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover

def One (w : Word) (v : Word) := v=w

def Matches (u v : Word) :=
  ∃ r, Face u r ∧ Mixed r ∧ ∃ f, Ratio (r.map f) v

def Raw (Q P : Word → Prop) :=
  ∀ v, P v → Mixed v → ∃ u, Q u ∧ Matches u v

theorem positive (h : Mixed v) : 0<v.length :=
  Nat.lt_of_lt_of_le (by decide) (HistoryShape.two h)

theorem onto (m : Mixed u) (r : Ratio (u.map f) v) : v⊆u.map f :=
  support (fun i => (r i).symm) (by simpa using positive m)

theorem namedMap (a : Named w f) (d : w.Nodup) : (w.map f).Nodup := by
  induction w with
  | nil => simp
  | cons i w ih =>
    obtain ⟨e,b⟩ := List.nodup_cons.mp d
    apply List.nodup_cons.mpr
    constructor
    · intro h
      obtain ⟨j,t,z⟩ := List.mem_map.mp h
      have := a j (by simp [t]) i (by simp) z
      exact e (this ▸ t)
    exact ih (fun x s y t => a x (List.mem_cons_of_mem _ s) y (List.mem_cons_of_mem _ t)) b

theorem permRatio (p : u.Perm v) : Ratio u v := by
  intro i
  rw [p.length_eq,p.count_eq]

#print axioms onto
#print axioms namedMap
#print axioms permRatio
end HistoryAtom
end Envelope
