import LayerFront
namespace Envelope
namespace WalkLayers
open AuditWalk
variable {es gs lo hi : Edges} {ids w : Word} {x y z n m k c : Nat} {ds : Sheet}

def add (es : Edges) (ds : Sheet) (n : Nat) :=
  ds ++ (next es ds n).map (·,n+1)

def loop (es : Edges) (ds : Sheet) (n : Nat) : Nat → Sheet
  | 0 => ds
  | k+1 => if (next es ds n).isEmpty then ds else loop es (add es ds n) (n+1) k

def partialSheet (es : Edges) (x k : Nat) := loop es [(x,0)] 0 k
def generate (es : Edges) (x : Nat) := partialSheet es x (radius es x)

theorem addLaw (a : Through es x n ds) : Through es x (n+1) (add es ds n) := by
  intro y m
  simp only [add,List.mem_append,List.mem_map,Prod.mk.injEq,nextLaw a,a y m]
  constructor
  · rintro (⟨p,h⟩|⟨_,p,rfl,rfl⟩)
    · exact ⟨p,by omega⟩
    exact ⟨p,Nat.le_refl _⟩
  rintro ⟨p,h⟩
  rcases Nat.eq_or_lt_of_le h with rfl|t
  · exact .inr ⟨_,p,rfl,rfl⟩
  exact .inl ⟨p,by omega⟩

theorem loopLaw (a : Through es x n ds) : Through es x (n+k) (loop es ds n k) := by
  induction k generalizing ds n with
  | zero => exact a
  | succ k ih =>
    rw [loop]
    split
    · rename_i e
      have v := (doneLaw a).mp (by simpa using e)
      intro y m
      rw [a]
      exact ⟨fun h => ⟨h.1,by omega⟩,fun h => (a _ _).mp ((v _ _).mpr h.1)⟩
    rw [show n+(k+1)=n+1+k by omega]
    exact ih (addLaw a)

theorem partialLaw : Through es x k (partialSheet es x k) := by
  have h : Through es x 0 [(x,0)] := by
    intro y m
    simp only [List.mem_singleton,Prod.mk.injEq]
    constructor
    · rintro ⟨rfl,rfl⟩
      exact ⟨⟨.start,fun _ _ => Nat.zero_le _⟩,Nat.le_refl _⟩
    rintro ⟨⟨p,_⟩,l⟩
    cases Nat.eq_zero_of_le_zero l
    cases p
    exact ⟨rfl,rfl⟩
  simpa [partialSheet] using loopLaw (k:=k) h

theorem generated : Lists es x (generate es x) := by
  intro y n
  rw [generate,partialLaw _ _]
  exact ⟨And.left,fun p => ⟨p,bound p⟩⟩

#print axioms partialLaw
#print axioms generated
end WalkLayers
end Envelope
