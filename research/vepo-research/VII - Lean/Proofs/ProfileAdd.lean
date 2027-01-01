import ProfileCharge
namespace Shared
namespace Profiles
variable {X : Type} {ts us : List (Mask X)} {s t : Mask X} {x y : X} {F : Family X}

namespace Rect
open Linear
variable {Y : Type} {vs ws : List (Mask Y)} {bs : List (Mask X × Mask Y)}

def cross (ts : List (Mask X)) (vs : List (Mask Y)) :=
  ts.flatMap fun t => vs.map fun u => rect (t,u)

def axes (us : List (Mask X)) (ws : List (Mask Y)) :=
  us.map (fun t => (t,truth Y)) ++ ws.map (fun u => (truth X,u))

theorem lengthCross : (cross ts vs).length=ts.length*vs.length := by
  unfold cross
  induction ts with
  | nil => simp
  | cons t ts ih => simp [ih,Nat.add_mul,Nat.add_comm]

theorem membership {a : Mask (X × Y)} :
    a∈cross ts vs ↔ ∃ t∈ts, ∃ u∈vs, rect (t,u)=a := by simp [cross]

theorem factor (a : truth X∈ts) (b : truth Y∈vs) (x y : X × Y) :
    same (allOf (cross ts vs)) x y ↔
      same (allOf ts) x.1 y.1 ∧ same (allOf vs) x.2 y.2 := by
  constructor
  · intro v
    constructor
    · intro t m
      simpa [rect,truth] using v _ (membership.mpr ⟨_,m,_,b,rfl⟩)
    intro t m
    simpa [rect,truth] using v _ (membership.mpr ⟨_,a,_,m,rfl⟩)
  rintro ⟨l,r⟩ t m
  obtain ⟨u,k,g,s,rfl⟩ := membership.mp m
  exact and_congr (l _ k) (r _ s)

theorem build (a : truth X∈ts) (b : truth Y∈vs)
    (p : least ts (allOf us)) (q : least vs (allOf ws)) :
    fits ts vs (axes us ws) ∧ reads ts vs (axes us ws) := by
  constructor
  · intro z m
    rcases List.mem_append.mp m with y|y
    · obtain ⟨t,k,rfl⟩ := List.mem_map.mp y
      exact ⟨p.1 _ k,b⟩
    obtain ⟨t,k,rfl⟩ := List.mem_map.mp y
    exact ⟨a,q.1 _ k⟩
  intro x y z
  constructor
  · apply p.2.1
    intro t m
    have k : (t,truth Y)∈axes us ws :=
      List.mem_append_left _ (List.mem_map.mpr ⟨_,m,rfl⟩)
    simpa [rect,truth] using z _ k
  apply q.2.1
  intro t m
  have k : (truth X,t)∈axes us ws :=
    List.mem_append_right _ (List.mem_map.mpr ⟨_,m,rfl⟩)
  simpa [rect,truth] using z _ k

theorem adds [Nonempty X] [Nonempty Y] (a : truth X∈ts) (b : truth Y∈vs)
    (p : least ts (allOf us)) (q : least vs (allOf ws))
    (d : us.Nodup) (e : ws.Nodup) (k : Nat) :
    (∃ bs, fits ts vs bs ∧ reads ts vs bs ∧ bs.length≤k) ↔ us.length+ws.length≤k := by
  constructor
  · rintro ⟨bs,h,g,l⟩
    exact Nat.le_trans (necessity h g d e
      (fun _ m => (leastLaw.mp p).1 ▸ (show allOf us _ from m))
      (fun _ m => (leastLaw.mp q).1 ▸ (show allOf ws _ from m))) l
  intro l
  obtain ⟨h,g⟩ := build a b p q
  exact ⟨_,h,g,by simpa [axes] using l⟩

#print axioms adds
end Rect
end Profiles
end Shared
