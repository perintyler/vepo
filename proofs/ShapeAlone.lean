import ShapeSingle
namespace Envelope
namespace HistoryShape
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {F f D : Nat → Nat} {P : Nat → Bool} {B d k m i j n a b c x y z t : Nat}

theorem alone (h : Bound I H B) (g : Bound I G B) (m : ¬Mixed w) :
    Seen I H G w ↔ Alone I H G w := by
  constructor
  · intro r x ix
    have a := Leaves.baseRoom I B
    have u := (r _ a.legal (Leaves.sep h a.late) (Leaves.sep g a.late) (fun _ => x)
      (fun i p j q _ => Classical.byContradiction fun z => m ⟨i,p,j,q,z⟩)
      (by simp [Over,ix])).2.1
    rwa [Prune.noPath,Prune.noPath] at u
  intro r E _ s t f _ o
  obtain ⟨e,l⟩ := idle (H:=Path E H) (f:=f) m
  have b := (idle (H:=Path E G) (f:=f) m).1
  refine ⟨e.trans b.symm,?_,by simp [e,b,Picks,Nat.not_le_of_gt l]⟩
  intro c
  by_cases u : 2≤w.length
  · obtain ⟨i,p⟩ := List.exists_mem_of_ne_nil w (show w≠[] by intro e;subst w;simp at u)
    have eq : w.map f=w.map (fun _ => f i) := by
      apply List.map_inj_left.mpr
      intro j q
      exact congrArg f (Classical.byContradiction fun z => m ⟨j,q,i,p,z⟩)
    rw [eq]
    rcases o _ (List.mem_map_of_mem p) with ix|v
    · rw [oldPicks s ix,oldPicks t ix]
      exact r _ ix _
    have a := newBest s v u
    have d := newBest t v u
    constructor
    · rintro ⟨l,_,y⟩
      exact ⟨l,0,(unique a y).1 ▸ d⟩
    rintro ⟨l,_,y⟩
    exact ⟨l,0,(unique d y).1 ▸ a⟩
  simp [Picks,u]

theorem singleCap (h : Bound I H B) (g : Bound I G B) :
    HistoryCaps.SameAt I H G 1 m ↔
      ∀ w, ¬Mixed w → w.length≤m → Alone I H G w := by
  constructor
  · intro r w a l
    apply (alone h g a).mp
    intro E j s t f _ o
    have b := (idle (H:=H) (f:=f) a).2
    exact r _ j s t _ o ⟨by omega,by simpa⟩
  intro r E j s t w o p
  have a : ¬Mixed w := by
    rintro ⟨x,u,y,v,z⟩
    have l := two (w:=w.eraseDups)
      ⟨x,List.mem_eraseDups.mpr u,y,List.mem_eraseDups.mpr v,z⟩
    have := p.1
    omega
  have e := (alone h g a).mpr (r w a p.2)
  simpa using e E j s t id (fun _ _ _ _ z => z) (by simpa)

#print axioms alone
#print axioms singleCap
end HistoryShape
end Envelope
