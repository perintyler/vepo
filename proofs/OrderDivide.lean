import OrderSplit
namespace Envelope
namespace OrderedDepth
open RankedFork
variable {ids w xs ys zs bs : Word} {a b i j x y c n m B d k e T : Nat} {q : Test} {v : Bool}

theorem preserve (r : Maps ids bs q v) :
    sizes ids (part xs q v) bs=sizes ids xs bs := by
  apply List.map_congr_left
  intro b m
  unfold size part
  rw [List.filter_filter]
  apply congrArg List.length
  apply List.filter_congr
  intro i _
  by_cases z : tag ids i=b
  · simp [z,r i (z.symm ▸ m)]
  simp [z]

theorem divide (g : Layout ids xs (ys++zs)) (l : Maps ids ys q false)
    (r : Maps ids zs q true) :
    Layout ids (part xs q false) ys ∧ Layout ids (part xs q true) zs := by
  obtain ⟨a,b,_⟩ := List.pairwise_append.mp g.sorted
  refine ⟨⟨a,fun _ m => g.listed _ (List.mem_append.mpr (.inl m)),?_⟩,
    ⟨b,fun _ m => g.listed _ (List.mem_append.mpr (.inr m)),?_⟩⟩
  · intro i p
    obtain ⟨t,f⟩ := inside.mp p
    exact (List.mem_append.mp (g.covers _ t)).resolve_right (fun u => by
      have := r i u;rw [f] at this;contradiction)
  intro i p
  obtain ⟨t,f⟩ := inside.mp p
  exact (List.mem_append.mp (g.covers _ t)).resolve_left (fun u => by
    have := l i u;rw [f] at this;contradiction)

theorem necessity (g : Layout ids xs bs) (h : Normal ids k xs) :
    Fits k (sizes ids xs bs) := by
  induction h generalizing bs with
  | leaf f p => exact .leaf ((leafLaw g).mpr ⟨f,p⟩)
  | @fork k xs q h _ ih =>
    obtain ⟨ys,zs,rfl,l,r⟩ := toBins g h
    obtain ⟨a,b⟩ := divide g l r
    have w := ih false a
    have v := ih true b
    rw [preserve l] at w
    rw [preserve r] at v
    rw [sizes,List.map_append]
    exact .fork w v

theorem sufficient (g : Layout ids xs bs) (h : Fits k (sizes ids xs bs)) :
    Normal ids k xs := by
  induction k generalizing bs xs with
  | zero =>
    cases h with
    | leaf l =>
      obtain ⟨t,p⟩ := (leafLaw g).mp l
      exact .leaf t p
  | succ k ih =>
    generalize e : sizes ids xs bs=w at h
    cases h with
    | leaf l =>
      rw [←e] at l
      obtain ⟨t,p⟩ := (leafLaw g).mp l
      exact .leaf t p
    | fork l r =>
      obtain ⟨ys,zs,rfl,f,t⟩ := List.map_eq_append_iff.mp e
      obtain ⟨q,h,v,u⟩ := fromBins g
      obtain ⟨a,b⟩ := divide g v u
      apply Normal.fork q h
      rintro (_|_)
      · apply ih a
        rw [preserve v]
        rwa [sizes,f]
      apply ih b
      rw [preserve u]
      rwa [sizes,t]

#print axioms necessity
#print axioms sufficient
end OrderedDepth
end Envelope
