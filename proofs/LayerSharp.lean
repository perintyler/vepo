import LayerStretch
namespace Envelope
namespace WalkLayers
open AuditWalk
variable {es gs lo hi : Edges} {ids w : Word} {x y z n m k c : Nat} {ds : Sheet}

def SameSupport (es gs : Edges) :=
  (∀ y, y∈sources es ↔ y∈sources gs) ∧
  (∀ y, y∈destinations es ↔ y∈destinations gs)

theorem retains (h : x∈sources es) : SameSupport es (stretch es x) := by
  obtain ⟨z,u,v⟩ := lowHead h
  obtain ⟨i,j,g,_⟩ := point h (Nat.le_refl _)
  constructor
  · intro y
    constructor
    · intro e
      exact List.mem_map.mpr ⟨(y,z),link.mpr ⟨e,u,by omega⟩,rfl⟩
    intro e
    obtain ⟨⟨_,_⟩,b,rfl⟩ := List.mem_map.mp e
    exact (link.mp b).1
  intro y
  constructor
  · intro e
    have t : grade es x y ≤ (core es x).length+1 := List.idxOf_le_length
    exact List.mem_map.mpr ⟨(i,y),link.mpr ⟨j,e,by omega⟩,rfl⟩
  intro e
  obtain ⟨⟨_,_⟩,b,rfl⟩ := List.mem_map.mp e
  exact (link.mp b).2.1

theorem sharp (es : Edges) (x : Nat) :
    ∃ gs y, SameSupport es gs ∧ Short gs x y (radius es x) := by
  by_cases h : x∈sources es
  · obtain ⟨i,j,g,p⟩ := point h (Nat.le_refl _)
    rw [radius,ite_eq_left h]
    by_cases b : sink es=true
    · rw [ite_eq_left b]
      obtain ⟨y,e,t⟩ := List.any_eq_true.mp b
      have m := of_decide_eq_true t
      have l : y∉line es x := by
        intro a
        rcases List.mem_cons.mp a with rfl|a
        · contradiction
        exact m (internal.mp a).2.2
      have q : grade es x y=(core es x).length+1 := List.idxOf_eq_length l
      exact ⟨_,y,retains h,.step p (link.mpr ⟨j,e,by omega⟩),fun k w => q ▸ ranked w⟩
    rw [ite_eq_right b]
    exact ⟨_,i,retains h,p,fun k w => by have := ranked w;omega⟩
  rw [radius,ite_eq_right h]
  exact ⟨es,x,⟨fun _ => Iff.rfl,fun _ => Iff.rfl⟩,.start,fun _ _ => Nat.zero_le _⟩

theorem invariant (s : SameSupport es gs) : radius es x=radius gs x := by
  have d : ∀ i, i∈core es x ↔ i∈core gs x := by simp only [internal,s.1,s.2,implies_true]
  have t : (core es x).length=(core gs x).length := by
    have f : ∀ a, (core a x).Nodup := fun _ => Arms.distinct _
    exact Nat.le_antisymm ((f es).length_le_of_subset (fun i m => (d i).mp m))
      ((f gs).length_le_of_subset (fun i m => (d i).mpr m))
  have e : sink es=sink gs := Bool.eq_iff_iff.mpr (by simp only [sink,List.any_eq_true,
    decide_eq_true_eq,s.1,s.2])
  simp only [radius,e,t,s.1]

theorem optimal :
    (∀ gs, SameSupport es gs → ∀ y n, Short gs x y n → n≤k) ↔ radius es x≤k := by
  constructor
  · intro u
    obtain ⟨_,_,s,p⟩ := sharp es x
    exact u _ s _ _ p
  exact fun b _ s _ _ p => Nat.le_trans (bound p) ((invariant s) ▸ b)

#print axioms sharp
#print axioms optimal
end WalkLayers
end Envelope
