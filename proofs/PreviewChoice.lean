import PreviewRules
namespace Cache
namespace Preview
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal
variable {X K E : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

noncomputable def choice (n d : Nat) (src : Cap X) (f : X → K) : Strategy K E :=
  fun q t => if q.length<n-d then remember (n-d) src f q else pending t

variable {n d : Nat} {k : K} {q : List (Event X E)}

theorem current (l : q.length+t.length≤n) :
    atCut d f (choice n d src f) q t =
      if q.length<n-d then remember (n-d) src f (q.map (Cache.encode f))
      else pending (t.map (Cache.encode f)) := by
  unfold atCut choice
  rw [List.length_map]
  split
  · rfl
  rw [List.take_of_length_le (by rw [List.length_map];omega)]

theorem has (l : q.length+t.length≤n) (v : Plan src [] (q++t))
    (h : Need k (t.map (Cache.encode f))) : k ∈ atCut d f (choice n d src f) q t := by
  rw [current l]
  split
  · next b => exact stores.mpr ⟨by simpa,seen v h⟩
  exact pendingMem.mpr h

theorem valid (l : q.length+t.length≤n) (v : Plan src [] (q++t))
    (s : Short n src dst f) (b : Room (n-d) src dst f) :
    Fits dst (atCut d f (choice n d src f) q t) := by
  rw [current l]
  split
  · exact Causal.fits b
  have h := horizon.mpr s _ (by rwa [List.length_append]) v
  rw [List.map_append] at h
  obtain ⟨p,a,r⟩ := Residence.cut (by simp [Fits]) h
  exact shrink a (distinct ..) (fun _ m => needed (pendingMem.mp m) r)

#print axioms current
#print axioms has
#print axioms valid
end Preview
end Cache
