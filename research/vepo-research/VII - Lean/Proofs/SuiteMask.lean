import SuiteBoundary
namespace Envelope
namespace Conformance
open AuditWalk Interval Copies Residual
variable {lo mid hi : Edges} {H G : Row} {I : Nat → Prop} {B x c n T : Nat} {ids w : Word} {f : Book}

abbrev Available := Edges → Test → Prop
variable {A : Available}

def SoundMask (ids : Word) (hi : Edges) (f : Book) (A : Available) :=
  ∀ es, es ⊆ hi →
    ((∀ r ∈ suite ids f, A es r → Pass (expose ids es) r) ↔ Equivalent ids es hi)

def Caught (ids : Word) (f : Book) (A : Available) (es : Edges) :=
  ∃ r ∈ suite ids f, A es r ∧ ¬ Pass (expose ids es) r

theorem coverage (h : Checked hi ids f) :
    SoundMask ids hi f A ↔ ∀ es, es ⊆ hi → ¬Equivalent ids es hi → Caught ids f A es := by
  constructor
  · intro s es a e
    apply Classical.byContradiction
    intro y
    apply e
    exact (s es a).mp (fun r m v => Classical.byContradiction (fun z => y ⟨r,m,v,z⟩))
  intro g es a
  constructor
  · intro p
    apply Classical.byContradiction
    intro z
    obtain ⟨r,m,v,t⟩ := g es a z
    exact t (p r m v)
  exact fun p r m _ => (complete h a).mpr p r m

def KeepsLoss (ids : Word) (hi : Edges) (f : Book) (A : Available) :=
  ∀ es mid, es ⊆ mid → Boundary ids hi mid →
    ∀ r ∈ suite ids f, A mid r → ¬Pass (expose ids mid) r → A es r

theorem frontier (h : Checked hi ids f) (d : KeepsLoss ids hi f A) :
    SoundMask ids hi f A ↔ ∀ es, Boundary ids hi es → Caught ids f A es := by
  rw [coverage h]
  constructor
  · exact fun p es e => p es e.1 e.2.1
  intro p es a t
  obtain ⟨mid,i,b⟩ := extend a t
  obtain ⟨r,m,v,z⟩ := p mid b
  exact ⟨r,m,d es mid i b r m v z,fun k => z (upward (member h m).1 i b.1 k)⟩

theorem staticMask (h : Checked hi ids f) (use : Test → Prop) :
    SoundMask ids hi f (fun _ => use) ↔
    ∀ es, Boundary ids hi es → ∃ r ∈ suite ids f, use r ∧ ¬Pass (expose ids es) r :=
  frontier h (fun _ _ _ _ _ _ v _ => v)

#print axioms coverage
#print axioms frontier
#print axioms staticMask
end Conformance
end Envelope
