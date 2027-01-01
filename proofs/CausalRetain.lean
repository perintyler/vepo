import CausalRules
namespace Cache
namespace Causal
open Envelope Envelope.HistoryFrontierTags Cache.Residence
variable {X K E : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n : Nat} {u : Rule K E} {x : X}

theorem bypass (a : Fits src p) (v : Plan src p t) (l : List X) :
    Plan src p (requests E false l ++ t) := by
  induction l with
  | nil => exact v
  | cons y l ih =>
    exact .step (post:=p) True.intro (fun _ m => .inl m) a ih

theorem possibleHit (a : Fits src [x]) (m : x∈l) :
    Plan src [] (requests E false l ++ [(.ok x,true)]) := by
  obtain ⟨b,c,rfl⟩ := List.append_of_mem m
  rw [requests,List.map_append,List.append_assoc]
  apply bypass (by simp [Fits])
  apply Plan.step (post:=[x])
  · exact True.intro
  · intro y h
    rw [List.mem_singleton] at h
    subst y
    exact .inr rfl
  · exact a
  exact bypass (t:=[(.ok x,true)]) a (.step (post:=[x]) (List.mem_singleton_self x) (fun _ h => .inl h) a .stop) c

theorem resident (a : Works n src dst f u) (b : l.length<n)
    (m : x∈l) (v : Fits src [x]) :
    f x ∈ u ((requests E false l).map (Cache.encode f)) :=
  (a.2 _ _ (by simpa [requests]) (possibleHit v m)).1

theorem fit (a : Works n src dst f u) (b : l.length<n) :
    Fits dst (u ((requests E false l).map (Cache.encode f))) := by
  rw [← List.reverse_reverse l] at b ⊢
  generalize l.reverse=r₀ at b ⊢
  cases r₀ with
  | nil => simp [requests,a.1,Fits]
  | cons x r =>
    rw [List.reverse_cons] at b ⊢
    generalize r.reverse=l' at b ⊢
    have v := bypass (E:=E) (src:=src) (p:=[]) (by simp [Fits])
      (t:=[(.ok x,false)]) (.step (post:=[]) True.intro (by simp [Allowed]) (by simp [Fits]) .stop) l'
    have r := (a.2 _ _ (by simp [requests];simp at b;omega) v).2.2
    simpa [requests] using r

#print axioms bypass
#print axioms possibleHit
#print axioms resident
#print axioms fit
end Causal
end Cache
