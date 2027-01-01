import ParetoLower
namespace Envelope
namespace ForkPareto
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open ForkLadder ForkLadder.Label ForkRepeat ForkWeight ForkReturn
variable {r : Nat}

def possible (ids : Word) (i k d n : Nat) :=
  2*ids.length≤d ∧ (if d=2*ids.length then minimumLength ids i k else cheap ids i k)≤n

def room (q : Question ids T) (d n : Nat) :=
  q.word.eraseDups.length≤d ∧ q.word.length≤n

def decidesAt (F : Edges → Prop) (ids : Word) (B i T d n : Nat) :=
  ∃ r : ForkDual.Sense ids T, decideOn F r B i ∧ room r.ask d n

def separatesAt (P : Question ids T → Prop) (d n : Nat) :=
  ∃ q : Question ids T, P q ∧ room q d n

theorem joint (s : Domain ids B i k) (l : B≤T)
    (F : Edges → Prop) (P : Question ids T → Prop)
    (p : ∀ es, F es → Bound (visible ids) (expose ids es) T ∧ detects ids es i k)
    (a : ∀ r : ForkDual.Sense ids T, decideOn F r B i → P r.ask)
    (b : ∀ q, P q → 2*ids.length≤q.word.eraseDups.length ∧ cheap ids i k≤q.word.length ∧
        (q.word.eraseDups.length≤2*ids.length → minimumLength ids i k≤q.word.length)) :
    (decidesAt F ids B i T d n ↔ possible ids i k d n) ∧
    (separatesAt P d n ↔ possible ids i k d n) := by
  have t : decidesAt F ids B i T d n → separatesAt P d n := by
    rintro ⟨r,u,v⟩
    exact ⟨_,a r u,v⟩
  have u : separatesAt P d n → possible ids i k d n := by
    rintro ⟨q,e,f,g⟩
    obtain ⟨v,z,c⟩ := b q e
    refine ⟨by omega,?_⟩
    split
    · have := c (by omega)
      omega
    omega
  have v : possible ids i k d n → decidesAt F ids B i T d n := by
    rintro ⟨c,e⟩
    split at e
    · obtain ⟨r,t,x,y⟩ := ForkReturn.template s l F p
      exact ⟨r,t,by omega,by omega⟩
    obtain ⟨r,t,x,y⟩ := template s l F p
    exact ⟨r,t,by omega,by omega⟩
  exact ⟨⟨u ∘ t,v⟩,⟨u,t ∘ v⟩⟩

#print axioms joint
end ForkPareto
end Envelope
