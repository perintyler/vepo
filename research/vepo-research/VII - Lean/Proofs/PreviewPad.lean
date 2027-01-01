import PreviewSufficient
namespace Cache
namespace Preview
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal
variable {X K E : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n d : Nat} {k : K} {q : List (Event X E)}
variable {u : Strategy K E}

def pad (X : Type) (d : Nat) (a : E) : List (Event X E) :=
  List.replicate d (.error a,false)

theorem idle (a : E) (h : Fits src p) (v : Plan src p t) (d : Nat) :
    Plan src p (pad X d a ++ t) := by
  induction d with
  | zero => exact v
  | succ d ih =>
    rw [pad,List.replicate_succ,List.cons_append]
    exact .step True.intro (fun _ m => .inl m) h ih

theorem hidden {x : X} (a : E) (d : Nat) (m : x∈l) (v : Fits src [x]) :
    Plan src [] (requests E false l ++ (pad X d a ++ [(Except.ok x,true)])) := by
  obtain ⟨b,c,rfl⟩ := List.append_of_mem m
  rw [requests,List.map_append,List.append_assoc]
  apply bypass (by simp [Fits])
  apply Plan.step (post:=[x])
  · exact True.intro
  · intro y h
    rw [List.mem_singleton] at h
    subst y
    exact .inr rfl
  · exact v
  apply bypass v
  exact idle a v (.step (post:=[x]) (List.mem_singleton_self _) (fun _ h => .inl h) v .stop) d

theorem common (a : E) (r : List (Event X E)) :
    atCut d f u q (pad X d a ++ r) = u (q.map (Cache.encode f)) (pad K d a) := by
  unfold atCut
  simp [pad,List.map_replicate,Cache.encode]

theorem delayed (a : E) (d : Nat) (x : X) :
    Need (f x) ((pad X d a ++ [(Except.ok x,true)]).map (Cache.encode f)) := by
  induction d with
  | zero => exact Or.inl ⟨rfl,rfl⟩
  | succ d ih =>
    rw [pad,List.replicate_succ,List.cons_append,List.map_cons]
    exact ih

#print axioms idle
#print axioms hidden
#print axioms common
#print axioms delayed
end Preview
end Cache
