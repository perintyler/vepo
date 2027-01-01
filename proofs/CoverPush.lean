import CoverScale
namespace Envelope
namespace HistoryCover
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q : Word → Prop} {F f D : Nat → Nat} {B d k m i j n a b c x y z t : Nat}

open HistoryShape FixedProbe

theorem transport (r : Ratio u v) (p : 0<u.length) (q : 0<v.length)
    (e : Exact H G u) (b : Best H v c n) : Best G v c n := by
  obtain ⟨j,t,a⟩ := carry r p q b
  apply (repeatedBest p).mp
  apply (permBest (cross.mp r)).mp
  rw [← a]
  exact (repeatedBest q).mpr ((e c j).mp t)

theorem transportScores (r : Ratio (u.map f) v) (p : Mixed u) (q : Mixed v)
    (e : Scores I H G u) : Scores I H G v := by
  intro F o c n
  have a : 0<v.length := Nat.lt_of_lt_of_le (by decide) (two q)
  have b : 0<u.length := Nat.lt_of_lt_of_le (by decide) (two p)
  have t : Over I ((u.map f).map F) := by
    intro x m
    obtain ⟨i,y,rfl⟩ := List.mem_map.mp m
    exact o _ (List.mem_map_of_mem (support r a y))
  have h : Exact H G ((u.map f).map F) := by
    rw [List.map_map] at t ⊢
    exact e _ t
  have d := push r F
  have l : 0<((u.map f).map F).length := by simpa
  have m : 0<(v.map F).length := by simpa
  exact ⟨transport d l m h,transport d l m (fun i j => (h i j).symm)⟩

theorem contains (p : Trial Q v) :
    ∃ w, Q w ∧ Mixed w ∧ Face w v := by
  obtain ⟨⟨i,a,j,b,z⟩,w,t,u⟩ := p
  exact ⟨w,t,⟨i,subset u a,j,subset u b,z⟩,u⟩

theorem extracted (h : Bound I H B) (g : Bound I G B) (r : Agree Q I H G)
    (p : Trial Q v) : Leaves.ReachEq I H G ∧ Scores I H G v := by
  obtain ⟨w,t,m,f⟩ := contains p
  have e := (law h g m).mp (r _ t)
  exact ⟨e.1,e.2 _ f p.1⟩

theorem mixed (h : Bound I H B) (g : Bound I G B) (a : Covers Q P)
    (r : Agree Q I H G) (t : P w) (m : Mixed w) : Seen I H G w := by
  have s : ∀ v, Face w v → Mixed v → Leaves.ReachEq I H G ∧ Scores I H G v := by
    intro v b p
    obtain ⟨u,e,f,z⟩ := a _ ⟨p,w,t,b⟩
    have d := extracted h g r e
    exact ⟨d.1,transportScores z e.1 p d.2⟩
  exact sound m ⟨(s _ (.inl rfl) m).1,fun v b p => (s v b p).2⟩

#print axioms transportScores
#print axioms mixed
end HistoryCover
end Envelope
