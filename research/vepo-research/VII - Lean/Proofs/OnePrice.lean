import OneWin
namespace Envelope
namespace ForkOne
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}

def hard (ids : Word) (i h : Nat) :=
  decide (3≤ids.length ∧ 2≤h) && (List.range i).any (fun j => !(ids.contains j))

def price (ids : Word) (i h : Nat) := if hard ids i h then 2 else 1

theorem three (d : ids.Nodup) :
    3≤ids.length ↔ ∃ x∈ids, ∃ a∈ids, ∃ b∈ids, a≠x ∧ b≠x ∧ a≠b := by
  constructor
  · intro t
    match ids with
    | x::a::b::_ =>
      simp at d
      exact ⟨x,by simp,a,by simp,b,by simp,by grind⟩
    | [] | [_] | [_,_] => simp at t
  rintro ⟨x,u,a,v,b,f,j,k,l⟩
  have q : [x,a,b]⊆ids := by
    intro y p
    simp at p
    grind
  have e : [x,a,b].Nodup := by simp;grind
  exact e.length_le_of_subset q

theorem hardLaw (s : Domain ids B i h) : hard ids i h=true ↔ Hard ids B i h := by
  simp only [hard,Bool.and_eq_true,decide_eq_true_eq,List.any_eq_true,List.mem_range,
    Bool.not_eq_true',Bool.eq_false_iff,ne_eq,List.contains_iff_mem,three s.clean]
  constructor
  · rintro ⟨⟨⟨x,u,p⟩,t⟩,j,v,f⟩
    exact ⟨x,j,s,t,v,f,u,p⟩
  rintro ⟨x,j,r⟩
  exact ⟨⟨⟨x,r.three⟩,r.spare⟩,j,r.early,r.free⟩

#print axioms hardLaw
end ForkOne
end Envelope
