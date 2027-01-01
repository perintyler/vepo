import ExitPair
namespace Envelope
namespace ForkExit
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
variable {A : Row} {q : Question ids T}

theorem last (s : Space ids B i h z j) (l : B≤T) (p : shape ids es i j)
    (t : c=i ∨ c=j) (r : Path q.ext (expose ids es) y c n) :
    ∃ x∈ids, (x,c)∈es ∧ ∃ m, base q B i y x m ∧ n=m+1 := by
  induction r with
  | old e =>
    obtain ⟨a,b⟩ := e
    rcases path s p b with ⟨rfl,_⟩|⟨g,rfl⟩
    · rcases t with rfl|rfl
      · exact (s.invisible a).elim
      exact (s.free a).elim
    exact ⟨_,a,g,0,.old ⟨a,.start⟩,rfl⟩
  | self f => exact (short (q:=q) s l t f).elim
  | step f m _ ih =>
    obtain ⟨x,hx,e,k,u,rfl⟩ := ih t
    exact ⟨x,hx,e,k+1,.step f m u,rfl⟩

theorem onward (s : Space ids B i h z j) (l : B≤T) (hx : x∈ids) (e : (x,c)∈es)
    (r : base q B i y x n) : Path q.ext (expose ids es) y c (n+1) := by
  induction r with
  | old v =>
    rcases path s normal v.2 with ⟨rfl,rfl⟩|⟨g,_⟩
    · exact .old ⟨hx,.step .start e⟩
    exact (s.invisible ((RankedFork.edge.mp g).2.2 ▸ hx)).elim
  | self f =>
    have := q.later _ f
    have := s.low _ hx
    omega
  | step f m _ ih => exact .step f m (ih hx e)

theorem toTarget (s : Space ids B i h z j) (l : B≤T) (hx : x∈ids)
    (r : base q B i y x n) : base q B i y i (n+1) :=
  onward s l hx (RankedFork.edge.mpr ⟨s.pos,hx,rfl⟩) r

#print axioms last
#print axioms onward
end ForkExit
end Envelope
