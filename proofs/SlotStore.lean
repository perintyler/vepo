import FailedSlots
import QuotaLaw
namespace Obstructions
namespace Store
open Resident
variable {Q : Type} {k : Nat}

abbrev Row (k : Nat) := Option (Fin k)
abbrev Data (Q : Type) (k : Nat) := Trace.Input (Row k) (Q → Bool)

def zero : Data Q k := fun _ _ => false

def query (q : Q) : Trace.Observer (Row k) (Q → Bool) Bool Unit :=
  .ask none (fun f => f q) (fun _ => .done ())

def legal (A : Q → Nat → Prop) (y : Data Q k) :=
  ∀ (j : Fin k) (q : Q), A q j.val → y (some j) q = y none q

def row (k : Nat) (e : Mask) (i : Nat) : Bag (Row k) :=
  fun r => ∃ j : Fin k, r = some j ∧ i = j.val ∧ ¬e i

theorem single (e : Mask) (i : Nat) (r s : Row k)
    (h : row k e i r) (g : row k e i s) : r = s := by
  obtain ⟨u,rfl,a,_⟩ := h
  obtain ⟨v,rfl,b,_⟩ := g
  rw [show u=v by omega]

theorem contiguous (e : Mask) : Convex k (row k e) := by
  rintro i j l ij jl _ r h g
  obtain ⟨u,rfl,a,m⟩ := h
  obtain ⟨v,d,b,_⟩ := g
  have := Option.some.inj d
  have e : j = i := by omega
  subst j
  exact ⟨u,rfl,a,m⟩

def ok (A : Q → Nat → Prop) (q : Q) (s : Bag (Row k)) :=
  verifies (legal A) zero query q s

theorem eligible (A : Q → Nat → Prop) (e : Mask) (q : Q) (i : Nat) (l : i < k) :
    canUse (ok A) (row k e) q i ↔ erase A e q i := by
  unfold ok
  rw [allRows]
  constructor
  · intro c
    apply Classical.byContradiction
    intro no
    classical
    let y : Data Q k := fun r u => match r with
      | none => decide (q=u)
      | some j => decide (q=u ∧ A u j.val)
    have v : legal A y := by
      intro j u h
      simp [y,h]
    have h := c y v (by
      rintro _ ⟨j,rfl,rfl,m⟩
      funext u
      have h : ¬ (q=u ∧ A u j.val) := by
        rintro ⟨rfl,h⟩
        exact no ⟨h,m⟩
      simp [zero,y]
      exact fun z a => h ⟨z,a⟩)
    simp [Trace.log,query,zero,y] at h
  · rintro ⟨a,m⟩ y h same
    let j : Fin k := ⟨i,l⟩
    have b := congrFun (same (some j) ⟨j,rfl,rfl,m⟩) q
    rw [h j q a] at b
    simpa [Trace.log,query,zero] using b

theorem realize (D : Q → Q → Prop) (A : Q → Nat → Prop) (e : Mask) :
    Works D (ok A) k (row k e) ↔ ∃ t, Plan D (erase A e) k t := by
  rw [assignment]
  constructor
  · rintro ⟨t,o,h⟩
    exact ⟨t,o,fun q => ⟨(h q).1,(eligible A e q _ (h q).1).mp (h q).2⟩⟩
  · rintro ⟨t,o,h⟩
    exact ⟨t,o,fun q => ⟨(h q).1,(eligible A e q _ (h q).1).mpr (h q).2⟩⟩

open Quota
theorem reliable {n : Nat} (pos : 0 < n) (e : Mask) :
    Works before (ok (Instance n (2*n+1))) (2*n+1) (row (2*n+1) e) ↔
      size e (2*n+1) ≤ n := by
  rw [realize,threshold pos]

#print axioms eligible
#print axioms realize
#print axioms reliable
end Store
end Obstructions
