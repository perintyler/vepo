import TollCross
namespace Envelope
namespace ForkToll
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open ForkExit
variable {A : Row} {q : Question ids T}

def proxy (B T i c : Nat) := if B≤c ∧ c<T then i else c

theorem replaceStep (g : Setup ids x y i B) (l : B+k≤T) (d : c≠y)
    (r : expose ids (cross ids x y B i k) a c n) :
    ∃ m, expose ids (graph ids B i) a (proxy B T i c) m ∧ m≤n := by
  obtain ⟨v,t⟩ := r
  have u := g.low _ v
  have z := g.lt
  have h : expose ids (graph ids B i) a i 1 :=
    ⟨v,.step .start (RankedFork.edge.mpr ⟨g.lt,v,rfl⟩)⟩
  cases t with
  | start =>
    rw [proxy,ite_eq_right (by omega)]
    exact ⟨0,⟨v,.start⟩,Nat.le_refl _⟩
  | step _ e =>
    have f : proxy B T i c=i := by
      rcases ForkHorizon.edge.mp e with ⟨_,rfl⟩|⟨r,b,_,p⟩
      · simp [proxy]
      simp only [point] at p
      unfold proxy
      grind
    rw [f]
    exact ⟨1,h,by omega⟩

theorem replaceVia (g : Setup ids x y i B) (l : B+k≤T) (d : c≠y)
    (r : wide q x y B i k a c n) :
    ∃ m, ForkExit.base q B i a (proxy B T i c) m ∧ m≤n := by
  induction r with
  | old v =>
    obtain ⟨m,h,t⟩ := replaceStep g l d v
    exact ⟨m,.old h,t⟩
  | self f =>
    have := q.later _ f
    rw [proxy,ite_eq_right (by omega)]
    exact ⟨0,.self f,Nat.le_refl _⟩
  | step f u _ ih =>
    obtain ⟨m,h,t⟩ := ih d
    exact ⟨m+1,.step f u h,by omega⟩

theorem replaceSum (g : Setup ids x y i B) (l : B+k≤T) (d : c≠y)
    (r : Sum (wide q x y B i k) w c n) :
    ∃ m, Sum (ForkExit.base q B i) w (proxy B T i c) m ∧ m≤n := by
  induction w generalizing n with
  | nil => exact ⟨n,r,Nat.le_refl _⟩
  | cons a w ih =>
    obtain ⟨b,t,v,p,rfl⟩ := r
    obtain ⟨f,u,l'⟩ := replaceVia g l d v
    obtain ⟨z,e,m⟩ := ih p
    exact ⟨f+z,⟨f,z,u,e,rfl⟩,by omega⟩

#print axioms replaceVia
#print axioms replaceSum
end ForkToll
end Envelope
