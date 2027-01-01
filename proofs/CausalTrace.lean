import CausalAll
namespace Cache
namespace Causal
open Envelope Envelope.HistoryFrontierTags Cache.Residence
variable {X K E : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n : Nat} {u : Rule K E}

theorem run (a : Works n src dst f u) (q : List (Event X E))
    (h : Plan src [] (q++t)) (b : q.length+t.length≤n) :
    Plan dst (u (q.map (Cache.encode f))) (t.map (Cache.encode f)) := by
  induction t generalizing q with
  | nil => exact .stop
  | cons e t ih =>
    rw [← List.singleton_append,← List.append_assoc] at h
    rw [List.length_cons] at b
    obtain ⟨x,y,z⟩ := a.2 q e (by omega) (prefixes h)
    have v := ih (q++[e]) h (by simp;omega)
    rw [List.map_append,List.map_singleton] at v
    exact .step x y z v

theorem valid (a : Works n src dst f u) : Within n E src dst f := by
  intro t b h
  have r := run (t:=t) a [] (by simpa) (by simpa)
  simpa [a.1] using r

#print axioms run
#print axioms valid
end Causal
end Cache
