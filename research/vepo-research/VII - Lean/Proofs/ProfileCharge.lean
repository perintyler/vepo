import ProfileRect
namespace Shared
namespace Profiles
variable {X : Type} {ts us : List (Mask X)} {s t : Mask X} {x y : X} {F : Family X}

namespace Rect
open Linear
variable {Y : Type} {vs ws : List (Mask Y)} {bs : List (Mask X × Mask Y)}

noncomputable def credit (p : Mask X × Mask Y) : List (Mask X) := by
  classical
  exact if p.1=truth X then [] else if p.2=truth Y then [p.1,p.1] else [p.1]

noncomputable def seats (bs : List (Mask X × Mask Y)) := bs.flatMap credit

theorem budget (bs : List (Mask X × Mask Y)) :
    (seats bs).length+(seats (bs.map Prod.swap)).length≤2*bs.length := by
  classical
  unfold seats
  induction bs with
  | nil => simp
  | cons p bs ih =>
    rw [List.flatMap_cons,List.map_cons,List.flatMap_cons,List.length_append,
      List.length_append,List.length_cons]
    have b : (credit p).length+(credit p.swap).length≤2 := by
      by_cases a : p.1=truth X <;> by_cases c : p.2=truth Y <;> simp [credit,a,c]
    omega

theorem used [Nonempty Y] (a : forcedSet ts t) (h : fits ts vs bs) (g : reads ts vs bs) :
    ∀ [DecidableEq (Mask X)], 2≤(seats bs).count t := by
  intro _
  obtain ⟨y⟩ := ‹Nonempty Y›
  obtain ⟨u,m,_⟩ := expose a h g y
  have b := active a
  obtain ⟨ls,rs,e⟩ := List.append_of_mem m
  have k : seats bs=seats ls++(credit (t,u)++seats rs) := by
    simp [e,seats]
  rw [k,List.count_append,List.count_append]
  by_cases r : u=truth Y
  · have : credit (t,u)=[t,t] := by simp [credit,b,r]
    rw [this]
    simp;omega
  have p : ∃ z, ¬u z := Classical.byContradiction fun no =>
    r (funext fun z => propext ⟨fun _ => trivial,
      fun _ => Classical.byContradiction fun d => no ⟨z,d⟩⟩)
  obtain ⟨z,f⟩ := p
  obtain ⟨v,w,d⟩ := expose a h g z
  have q : (t,v)∈ls++rs := by
    rw [e,List.mem_append,List.mem_cons] at w
    apply List.mem_append.mpr
    rcases w with l|l|l
    · exact Or.inl l
    · cases l;contradiction
    exact Or.inr l
  have j : t∈seats ls++seats rs := by
    unfold seats
    rw [← List.flatMap_append]
    exact List.mem_flatMap.mpr ⟨_,q,by simp [credit,b];split <;> simp⟩
  have l := List.count_pos_iff.mpr j
  rw [List.count_append] at l
  have : credit (t,u)=[t] := by simp [credit,b,r]
  rw [this]
  simp;omega

theorem necessity [Nonempty X] [Nonempty Y] (h : fits ts vs bs) (g : reads ts vs bs)
    (d : us.Nodup) (e : ws.Nodup) (a : ∀ t∈us, forcedSet ts t)
    (b : ∀ u∈ws, forcedSet vs u) : us.length+ws.length≤bs.length := by
  classical
  have l := double us (seats bs) d (fun t m => used (a t m) h g)
  obtain ⟨r,s⟩ := swap h g
  have k := double ws (seats (bs.map Prod.swap)) e (fun t m => used (b t m) r s)
  have := budget bs
  omega

#print axioms necessity
end Rect
end Profiles
end Shared
