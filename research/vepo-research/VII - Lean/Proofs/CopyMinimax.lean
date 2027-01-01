import CopyExtrema
namespace CutModel
namespace Transport
open Allocation Records

def target (vs : List Nat) (es : List Lot) (v : Volume) (x : Bits) :=
  2*(mass v x vs-coupling x es)

def center (vs : List Nat) (es : List Lot) (v w : Volume) (bs : List (List Word)) :=
  objective Flow.probe es bs+drift vs v w

def uniform (vs : List Nat) (es : List Lot) (v : Volume) (bs : List (List Word))
    (z k : Int) := ∀ x, -k≤objective x es bs-target vs es v x-z ∧
      objective x es bs-target vs es v x-z≤k

theorem fixed (vs : List Nat) (es : List Lot) (v w : Volume) (bs : List (List Word))
    (z k : Int) (a : vs.Nodup) (h : domain vs es) (p : documents es w bs) :
    uniform vs es v bs z k ↔
      distance vs v w+max (z-center vs es v w bs) (center vs es v w bs-z)≤k := by
  have e (x : Bits) : objective x es bs-target vs es v x-z =
      gap vs v w x+center vs es v w bs-z := by
    rw [objectiveLaw vs es w bs a h p x,target,gap,center]
    omega
  constructor
  · intro m
    have i := m (sign v w)
    have j := m (sign w v)
    rw [e] at i j
    have b := ends vs v w Flow.probe
    omega
  intro q x
  rw [e]
  have := ends vs v w x
  omega

theorem minimax (vs : List Nat) (es : List Lot) (v : Volume) (k : Int)
    (a : vs.Nodup) (h : domain vs es) :
    (∃ w bs z, documents es w bs ∧ uniform vs es v bs z k) ↔ deficit vs es v≤k := by
  rw [deficit,← distanceLaw _ _ _ _ a h]
  constructor
  · rintro ⟨w,bs,z,p,e⟩
    rw [fixed _ _ _ _ _ _ _ a h p] at e
    exact ⟨w,bs,p,by omega⟩
  rintro ⟨w,bs,p,e⟩
  exact ⟨w,bs,center vs es v w bs,p,(fixed _ _ _ _ _ _ _ a h p).mpr (by omega)⟩

#print axioms fixed
#print axioms minimax
end Transport
end CutModel
