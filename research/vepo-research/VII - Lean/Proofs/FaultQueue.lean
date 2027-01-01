import FaultTruth
namespace Envelope
namespace HistoryFault
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {f e : Nat} {r : X → Bool} {alt : Word → X → Bool} {A : ReplyCost.Tree X} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryBasis ReplyCost

theorem repeated (p : S.Nodup) (t : w∈queue S f) :
    w∈S ∧ (queue S f).count w=f+1 := by
  obtain ⟨y,h,e⟩ := List.mem_flatMap.mp t
  obtain rfl := (List.mem_replicate.mp e).2
  refine ⟨h,?_⟩
  clear e t
  induction S with
  | nil => simp at h
  | cons x S ih =>
    obtain ⟨a,d⟩ := List.nodup_cons.mp p
    rw [queue,List.flatMap_cons,List.count_append]
    rcases List.mem_cons.mp h with rfl|t
    · have b : w∉queue S f := by
        intro r
        obtain ⟨i,s,q⟩ := List.mem_flatMap.mp r
        exact a ((List.mem_replicate.mp q).2.symm ▸ s)
      unfold queue at b
      rw [List.count_eq_zero_of_not_mem b]
      simp
    have z : w∉List.replicate (f+1) x := by
      intro r
      exact a ((List.mem_replicate.mp r).2 ▸ t)
    rw [List.count_eq_zero_of_not_mem z,Nat.zero_add]
    exact ih d t

def adaptivePrice (p f e : Nat) := if p=0 then 0 else p*(f+1)+f+e
def fixedPrice (p f e : Nat) := p*(2*f+e+1)

theorem adaptiveLower (b : Basis P S) (t : Robust test P A f e n) :
    adaptivePrice S.length f e≤n := by
  unfold adaptivePrice
  split
  · omega
  obtain ⟨u,v,d⟩ := adversaries b t
  have l : 0<(queue S f).length := by rw [extent];exact Nat.mul_pos (by omega) (by omega)
  rw [← extent]
  apply many (copies d f) l u
  intro w m
  obtain ⟨p,x⟩ := repeated (distinct b) m
  rw [x,Nat.add_sub_cancel]
  exact v w p

#print axioms repeated
#print axioms adaptiveLower
end HistoryFault
end Envelope
