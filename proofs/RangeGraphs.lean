import RangeOrder
namespace Envelope
namespace Interval
open AuditWalk
variable {lo mid hi : Edges} {D : Labels} {x y z a b c n m k : Nat} {ids w : Word}

variable {H M G : Row} {I : Nat → Prop}

def Equivalent (ids : Word) (lo hi : Edges) :=
  Pure (visible ids) (expose ids lo) (expose ids hi)

theorem monoSum (a : lo ⊆ hi) (t : Sum (expose ids lo) w c n) :
    Sum (expose ids hi) w c n := by
  induction w generalizing n with
  | nil => exact t
  | cons i w ih =>
    obtain ⟨_,_,⟨j,u⟩,v,rfl⟩ := t
    exact ⟨_,_,⟨j,more a u⟩,ih v,rfl⟩

theorem mono (a : lo ⊆ hi) :
    Dominates (visible ids) (expose ids lo) (expose ids hi) :=
  fun _ _ _ _ _ u => ⟨_,_,monoSum a u,.inr ⟨rfl,Nat.le_refl _⟩⟩

theorem chain (a : Equivalent ids lo mid) (b : Equivalent ids mid hi) :
    Equivalent ids lo hi :=
  fun w o l c n => (a w o l c n).trans (b w o l c n)

theorem reverse (a : Equivalent ids lo hi) : Equivalent ids hi lo :=
  fun w o l c n => (a w o l c n).symm

theorem stays (s : Equivalent ids lo hi) (b : Between lo hi mid) :
    Equivalent ids lo mid := convex (mono b.1) (mono b.2) s

def Uniform (ids : Word) (family : Edges → Prop) :=
  ∀ a b, family a → family b → Equivalent ids a b

theorem interval (a : lo ⊆ hi) :
    Uniform ids (Between lo hi) ↔ Equivalent ids lo hi := by
  constructor
  · intro p
    exact p _ _ ⟨fun _ e => e,a⟩ ⟨a,fun _ e => e⟩
  exact fun p _ _ b d => chain (reverse (stays p b)) (stays p d)

theorem correlated {family sample : Edges → Prop}
    (legal : ∀ e, sample e → family e)
    (bracket : ∀ e, family e → ∃ a b, sample a ∧ sample b ∧ Between a b e) :
    Uniform ids family ↔ Uniform ids sample := by
  constructor
  · exact fun h a b p q => h a b (legal _ p) (legal _ q)
  intro h u v p q
  obtain ⟨a,b,x,y,z⟩ := bracket u p
  obtain ⟨i,j,r,s,t⟩ := bracket v q
  exact chain (reverse (stays (h a b x y) z)) (chain (h a i x r) (stays (h i j r s) t))

#print axioms interval
#print axioms correlated
end Interval
end Envelope
