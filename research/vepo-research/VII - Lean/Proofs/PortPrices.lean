import Relay
namespace Envelope
namespace Arms
variable {B j r u d x c n : Nat}

theorem below (b : 2 < B) (p : 2 ≤ j) (h : x < B+j) :
    Path (relay B j r u) (arms d) x c n ↔ Path (ramp B (j-1)) (arms d) x c n := by
  have eq {z} (l : z < B+j) : (relay B j r u).parents z = (ramp B (j-1)).parents z := by
    simp [relay,show z ≠ B+j+r by omega,show ¬ B+j ≤ z by omega]
  constructor
  · intro q
    induction q with
    | old t => exact .old t
    | self f =>
      obtain ⟨a,_⟩ := f
      exact .self ⟨a,by omega⟩
    | step f m _ ih =>
      have t := (relayEdges b p f m).1
      rw [eq h] at m
      obtain ⟨a,_⟩ := f
      exact .step ⟨a,by omega⟩ m (ih t)
  intro q
  induction q with
  | old t => exact .old t
  | self f =>
    obtain ⟨a,_⟩ := f
    exact .self ⟨a,by omega⟩
  | @step z y _ _ f m _ ih =>
    have g : (relay B j r u).fresh z := ⟨f.1,by omega⟩
    rw [← eq h] at m
    exact .step g m (ih (relayEdges b p g m).1)

theorem headPrices (b : 2 < B) (p : 2 ≤ j) (a : c ≤ 2) :
    Path (relay B j r u) (arms d) (B+(j-1)) c n ↔
    (c=0 ∧ n=j) ∨ (c=1 ∧ n=1) ∨ (c=2 ∧ (n=d+1 ∨ n=j+d)) := by
  rw [below b p (by omega),top b (by omega) a,show j-1+1=j by omega]

theorem portPrices (b : 2 < B) (p : 2 ≤ j) (m : x ∈ ports B j r) :
    let H := Path (relay B j r u) (arms d)
    let cost := if x < B+j+u then d+1 else d+2
    (H x 0 (j+1) ∧ ∀ n, H x 0 n → j+1 ≤ n) ∧
    (H x 2 cost ∧ ∀ n, H x 2 n → cost ≤ n) := by
  simp [ports,List.mem_range'] at m
  obtain ⟨i,l,e⟩ := m
  let E := relay B j r u
  have f : E.fresh x := ⟨by omega,by omega⟩
  have ps : E.parents x =
      if x < B+j+u then [B+(j-1),1] else [B+(j-1)] := by
    simp [E,relay,show x ≠ B+j+r by omega,show B+j ≤ x by omega]
  have hd : B+(j-1) ∈ E.parents x := by rw [ps];split <;> simp
  have parent {y} (v : y ∈ E.parents x) : y=B+(j-1) ∨ y=1 ∧ x < B+j+u := by
    rw [ps] at v
    split at v <;> simp at v <;> omega
  have t : tips 1 := by unfold tips;omega
  refine ⟨⟨.step f hd ((headPrices b p (by decide)).mpr (by omega)),?_⟩,?_,?_⟩
  · intro n q
    rcases (branch (relaySep b) f).mp q with z|⟨y,h,k,v,rfl⟩
    · omega
    rcases parent h with rfl|⟨rfl,_⟩
    · have := (headPrices b p (by decide)).mp v
      omega
    have := (fromOld (relaySep b) t).mp v
    unfold arms at this
    omega
  · split
    · rename_i z
      exact .step f (show 1 ∈ E.parents x by simp [ps,z]) (.old ⟨t,.inr ⟨rfl,rfl⟩⟩)
    · exact .step f hd ((headPrices b p (by decide)).mpr (by omega))
  · intro n q
    rcases (branch (relaySep b) f).mp q with z|⟨y,h,k,v,rfl⟩
    · omega
    rcases parent h with rfl|⟨rfl,a⟩
    · have := (headPrices b p (by decide)).mp v
      split <;> omega
    have := (fromOld (relaySep b) t).mp v
    unfold arms at this
    simp [a];omega

#print axioms portPrices
end Arms
end Envelope
