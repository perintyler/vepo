import SuiteMask
namespace Envelope
namespace EmitGraph
open AuditWalk Leaves
variable {es gs lo hi : Edges} {ids w : Word} {E : Extension} {x y z n c a K T B s : Nat} {H : Row}

def Prints (E : Extension) (gs : Edges) :=
  ∀ x y, (x,y)∈gs ↔ E.fresh x ∧ y∈E.parents x

def Matches (ids : Word) (es : Edges) (E : Extension) (gs : Edges) :=
  ∀ x, Vis (visible ids) E x → ∀ y n,
    Walk (es++gs) x y n ↔ Path E (expose ids es) x y n

theorem prepend (e : (x,y)∈es) (u : Walk es y z n) : Walk es x z (n+1) := by
  induction u with
  | start => exact .step .start e
  | step _ p ih => exact .step ih p

theorem forward (p : Prints E gs) (u : Path E (expose ids es) x y n) :
    Walk (es++gs) x y n := by
  induction u with
  | old t => exact Interval.more (fun _ m => List.mem_append_left _ m) t.2
  | self _ => exact .start
  | step f m _ ih => exact prepend (List.mem_append_right _ ((p _ _).mpr ⟨f,m⟩)) ih

def Starts (ids : Word) (E : Extension) :=
  ∀ x, E.fresh x → x∉ids → ∀ y ∈ E.parents x, Vis (visible ids) E y

def Recovers (ids : Word) (es : Edges) (E : Extension) :=
  ∀ x, E.fresh x → x∉ids → ∀ y, (x,y)∈es → y∈E.parents x

def ClosedOld (ids : Word) (es : Edges) (E : Extension) :=
  ∀ i ∈ ids, ∀ x n, Walk es i x n → E.fresh x →
    ∀ y ∈ E.parents x, Path E (expose ids es) i y (n+1)

theorem zero (u : Path E (expose ids es) x y 0) :
    x=y ∧ Vis (visible ids) E x := by
  cases u with
  | old t => cases t.2; exact ⟨rfl,.inl t.1⟩
  | self f => exact ⟨rfl,.inr f⟩

theorem one (u : Path E (expose ids es) x y 1) :
    (x∈ids ∧ (x,y)∈es) ∨ (y∈E.parents x ∧ Vis (visible ids) E y) := by
  cases u with
  | old t =>
    cases t.2 with
    | step p e => cases p; exact .inl ⟨t.1,e⟩
  | step _ m q =>
    obtain ⟨rfl,v⟩ := zero q
    exact .inr ⟨m,v⟩

#print axioms forward
end EmitGraph
end Envelope
