import ForkInterior
namespace Envelope
namespace ForkHorizon
open RankedFork AuditWalk ForkClass
variable {ids w hs : Word} {es : Edges} {I : Nat → Prop} {H : Row} {a b x y z c d i B h k m n : Nat}

def Covers (ids : Word) (es : Edges) (hs : Word) :=
  ∀ x y, (x,y)∈es → y∉ids → y∈hs

def Last (ids : Word) (i : Nat) := ∀ y∈ids, y<i

def HighEnough (ids : Word) (i h k : Nat) :=
  2≤k ∧ (h+2≤k ∨ (Last ids i ∧ h+1≤k))

theorem hidden (g : Covers ids es hs) : Interior ids es hs := by
  intro x v y _ _ z d a b p _
  cases p with
  | start => exact (d v).elim
  | step _ t => exact g _ _ t d

theorem stop (g : Interior ids es hs) (r : HighEnough ids i hs.length k)
    (s : Limit (visible ids) (expose ids es) i k) :
    Apart (visible ids) (expose ids es) := by
  rintro x y u v d ⟨n,_,p⟩
  obtain ⟨m,⟨a,l,b,f,t,q⟩,e⟩ := crossing g (n:=n) ⟨x,u,y,v,d,p⟩
  have h := s a b l f t m ⟨l,q⟩
  unfold Before at h
  rcases r.2 with j|⟨z,_⟩
  · omega
  have := z b f
  omega

def Sufficient (ids : Word) (es : Edges) (B i k : Nat) :=
  Through (visible ids) (expose ids es) (row (visible ids) B i) k ↔
    Pure (visible ids) (expose ids es) (row (visible ids) B i)

theorem horizon (m : Many (visible ids)) (v : World (visible ids) B i)
    (g : Interior ids es hs) (r : HighEnough ids i hs.length k) :
    Sufficient ids es B i k := by
  refine ⟨fun p => ?_,fun p w o l _ => p w o l⟩
  rcases Nat.eq_or_lt_of_le v.1 with e|b
  · subst i
    exact (independent unit).mpr ((flatCase unit r.1).mp p)
  obtain ⟨a,d⟩ := (criterion unit m v.2 b r.1).mp p
  exact (common unit m v.2 b).mpr ⟨a,stop g r d⟩

theorem general (m : Many (visible ids)) (v : World (visible ids) B i)
    (g : Covers ids es hs) : Sufficient ids es B i (hs.length+2) :=
  horizon m v (hidden g) ⟨by omega,.inl (Nat.le_refl _)⟩

#print axioms horizon
#print axioms general
end ForkHorizon
end Envelope
