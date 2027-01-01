import WeightTotals
namespace Envelope
namespace ForkWeight
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
variable {A : Row} {q : Question ids T}
open ForkExit

variable (t : Tight q B i h z j)
include t

theorem byTip (r : a∈q.word) :
    ids.length+mark (ForkExit.kept q B i) a≤total ids (fun y => fee q B i y a)+1 := by
  by_cases u : a∈ForkExit.kept q B i
  · obtain ⟨y,v,f⟩ := missAt t u
    have b := atLeast (f:=fun y => fee q B i y a) v
    have e : fee q B i y a=ids.length := by simp [fee,f,u]
    simp only [mark,ite_eq_left u]
    omega
  obtain ⟨y,v,f⟩ := off t r u
  simp only [mark,ite_eq_right u,Nat.add_zero]
  apply allBut _ t.space.clean (a:=y)
  intro b w d
  have n : ¬ForkExit.hit (ForkExit.base q B i) i a b := fun g => d (f.2 b w g)
  simp [fee,u,n]

theorem aggregate :
    q.word.length*ids.length+ids.length≤total ids (fun y => total q.word (fee q B i y))+q.word.length := by
  have p : ids.length≤total q.word (mark (ForkExit.kept q B i)) := by
    rw [marksTotal,←keptSize t]
    apply uniqueKept.length_le_of_subset
    intro a r
    exact List.mem_filter.mpr ⟨ForkExit.within r,decide_eq_true r⟩
  have b := leTotal (w:=q.word)
    (f:=fun a => ids.length+mark (ForkExit.kept q B i) a)
    (g:=fun a => total ids (fun y => fee q B i y a)+1) (fun _ => byTip t)
  rw [addTotal,addTotal,constTotal,constTotal,Nat.mul_one] at b
  rw [swap]
  omega

#print axioms byTip
#print axioms aggregate
end ForkWeight
end Envelope
