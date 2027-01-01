import RangeSheet
namespace Envelope
namespace Interval
open AuditWalk
variable {lo mid hi : Edges} {D : Labels} {x y z a b c n m k : Nat} {ids w : Word}

variable {H M G : Row} {I : Nat → Prop}

theorem trans (a : Improves H M w) (b : Improves M G w) : Improves H G w := by
  intro x n t
  obtain ⟨y,m,u,v⟩ := a _ _ t
  obtain ⟨z,k,f,g⟩ := b _ _ u
  exact ⟨_,_,f,by unfold Before at *;omega⟩

theorem down (eq : Exact H G w) : Improves G H w := by
  intro c n p
  obtain ⟨y,k,t⟩ := Envelope.attain p
  exact ⟨y,k,((eq y k).mpr t).1,t.2 c n p⟩

theorem optimal (a : Improves H G w) :
    Exact H G w ↔ ∀ c n, Best G w c n → Sum H w c n := by
  constructor
  · exact fun e c n t => ((e c n).mpr t).1
  intro v
  have b : Improves G H w := by
    intro c n p
    obtain ⟨y,k,t⟩ := Envelope.attain p
    exact ⟨y,k,v _ _ t,t.2 c n p⟩
  exact fun _ _ => ⟨transfer a b,transfer b a⟩

theorem interior (a : Improves H M w) (b : Improves M G w)
    (eq : Exact H G w) : Exact H M w := by
  have t := trans b (down eq)
  exact fun _ _ => ⟨transfer a t,transfer t a⟩

def Dominates (I : Nat → Prop) (H G : Row) :=
  ∀ w, Over I w → 2≤w.length → Improves H G w

theorem convex (a : Dominates I H M) (b : Dominates I M G) (eq : Pure I H G) :
    Pure I H M := fun w o l => interior (a w o l) (b w o l) (eq w o l)

theorem upperWitness (a : Dominates I H G) :
    Pure I H G ↔ ∀ w, Over I w → 2≤w.length → ∀ c n, Best G w c n → Sum H w c n :=
  ⟨fun e w o l => (optimal (a w o l)).mp (e w o l),
    fun e w o l => (optimal (a w o l)).mpr (e w o l)⟩

#print axioms upperWitness
#print axioms convex
end Interval
end Envelope
