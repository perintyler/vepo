import PreviewPad
namespace Cache
namespace Preview
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal
variable {X K E : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n d : Nat} {k : K} {q : List (Event X E)}
variable {u : Strategy K E}

theorem necessary (a : E) (h : Correct n d src dst f u) : Room (n-d) src dst f := by
  intro ks z b s
  obtain ⟨l,rfl,v⟩ := representatives s
  rw [List.length_map] at b
  have r : Plan src [] (requests E false l ++ pad X d a) := by
    apply bypass (by simp [Fits])
    simpa using idle a (src:=src) (p:=[]) (t:=[]) (by simp [Fits]) .stop d
  have j := h.2.1 _ _ (by simp [requests,pad];omega) r
  have m := common (d:=d) (f:=f) (u:=u) (q:=requests E false l) a []
  rw [List.append_nil] at m
  rw [m] at j
  apply shrink j z
  intro k g
  obtain ⟨x,p,rfl⟩ := List.mem_map.mp g
  have w := hidden a d p (v x p)
  have c := suffix h (by simp [requests,pad];omega) w
  rw [common] at c
  exact needed (delayed a d x) c

theorem law [Nonempty E] :
    ExistsRule n d E src dst f ↔ Short n src dst f ∧ Room (n-d) src dst f := by
  obtain ⟨a⟩ := ‹Nonempty E›
  exact ⟨fun ⟨_,h⟩ => ⟨short h,Preview.necessary a h⟩,
    fun ⟨s,b⟩ => ⟨_,Preview.sufficient s b⟩⟩

#print axioms necessary
#print axioms law
end Preview
end Cache
