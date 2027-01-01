import SkewLaw
namespace Envelope
namespace ForkSkew
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open ForkLadder ForkLadder.Label ForkRepeat ForkWeight
variable {r : Nat}

def layers (ids : Word) (T h : Nat) := tags ids T (h-2)
def rounds (ids : Word) (h : Nat) := h-(ids.length+1)

theorem config (s : Domain ids B i h) (l : B≤T) (p : ids.length<h) :
    ids⊆layers ids T h ∧ ids.length+rounds ids h+1=h ∧ h≤(layers ids T h).length+2 := by
  have b : Below (visible ids) T := fun _ v => Nat.lt_of_lt_of_le (s.low _ v) l
  obtain ⟨a,_,e⟩ := tagsLaw (k:=h-2) s.clean b
  exact ⟨a,by unfold rounds;omega,by rw [layers,e];omega⟩

theorem longLaw (g : Bound (visible ids) (expose ids es) T)
    (s : Domain ids B i h) (l : B≤T) (v : Fits ids es i h) (p : ids.length<h) :
    verdict ids (layers ids T h) T i (rounds ids h) (expose ids es) ↔ InClass ids B i es := by
  obtain ⟨a,b,c⟩ := config s l p
  rw [law g unit s (Nat.lt_of_lt_of_le s.pos l) a,b,←collapses s v]
  simp only [and_iff_left_of_imp (fun _ => c)]

theorem lengths (d : ids.Nodup) (p : ids.length<h) :
    (inputs ids T i (rounds ids h)).eraseDups.length=2*ids.length ∧
    (inputs ids T i (rounds ids h)).length=minimumLength ids i h := by
  constructor
  · rw [unique d]
    simp [ForkLadder.raw,middle,ForkLadder.upper];omega
  rw [inputs,List.length_append,trialLength,extra,middle,List.length_map,minimumLength,
    ite_eq_left p,Nat.mul_comm]
  have e : rounds ids h+2=h-ids.length+1 := by unfold rounds;omega
  rw [e]

#print axioms longLaw
#print axioms lengths
end ForkSkew
end Envelope
