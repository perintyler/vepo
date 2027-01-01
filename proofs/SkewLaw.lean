import SkewBest
namespace Envelope
namespace ForkSkew
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open ForkLadder ForkLadder.Label ForkRepeat ForkWeight
variable {r : Nat}

def verdict (ids w : Word) (T i r : Nat) (H : Row) :=
  let R := J ids w T H
  let xs := inputs ids T i r
  Picks R xs i ∧ Picks R (maxima R xs) i

theorem law (g : Bound (visible ids) H T) (e : UnitRows (visible ids) H)
    (s : Domain ids B i h) (b : i<T) (a : ids⊆w) :
    verdict ids w T i r H ↔ Direct (visible ids) H i ∧
      Far ids H (ids.length+r+1) ∧ ids.length+r+1≤w.length+2 := by
  simp only [verdict,retainedList g s.clean a]
  constructor
  · rintro ⟨p,q⟩
    obtain ⟨f,t⟩ := requireAll g e s b a p
    exact ⟨ForkRepeat.shared a g e s.invisible b f q,t⟩
  rintro ⟨f,z,l⟩
  have := ForkPool.many s.many
  have len : ids.length≤(inputs ids T i r).length := by
    rw [inputs,List.length_append,trial,List.length_append,ForkLadder.upper,List.length_map];omega
  exact ⟨⟨by omega,_,best g e s b a l f z⟩,
    by simp [ForkLadder.upper];omega,_,top g e s b a l f z⟩

theorem collapses (s : Domain ids B i h) (v : Fits ids es i h) :
    Direct (visible ids) (expose ids es) i ∧ Far ids (expose ids es) h ↔ InClass ids B i es := by
  rw [member s,ForkClass.common unit s.many s.invisible s.pos]
  constructor
  · rintro ⟨f,t⟩
    obtain ⟨a,hs,l,c⟩ := v
    refine ⟨f,?_⟩
    rintro x y u w d ⟨n,_,p⟩
    obtain ⟨m,⟨b,j,k,z,g,r⟩,e⟩ := ForkHorizon.crossing (excludeParent c (localOnly a f)) (n:=n)
      ⟨x,u,y,w,d,p⟩
    have := t b k j z g m ⟨j,r⟩
    omega
  rintro ⟨f,t⟩
  exact ⟨f,fun x y u w d n r => (t _ _ u w d ⟨n,r⟩).elim⟩

#print axioms law
#print axioms collapses
end ForkSkew
end Envelope
