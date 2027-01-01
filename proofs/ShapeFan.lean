import ShapeAlone
namespace Envelope
namespace HistoryShape
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {F f D : Nat → Nat} {P : Nat → Bool} {B d k m i j n a b c x y z t : Nat}

theorem limit (p : x∈w) : x≤w.sum := by
  induction w with
  | nil => simp at p
  | cons i v ih =>
    rw [List.sum_cons]
    rcases List.mem_cons.mp p with rfl|u
    · omega
    have := ih u
    omega

def fan (w : Word) (B a : Nat) : Extension where
  fresh z := ∃ i∈w, z=B+i
  parents _ := [a]

def mark (B y b i : Nat) := if i=y then b else B+i

theorem fanLegal (p : I a) : Legal I (fan w B a) := by
  constructor
  · refine ⟨B+w.sum+1,?_⟩
    rintro _ ⟨x,h,rfl⟩
    have := limit h
    omega
  refine ⟨id,fun _ _ i m => ?_⟩
  obtain rfl := List.mem_singleton.mp m
  exact .inl p

theorem fanSep (h : Bound I H B) : Separate I H (fan w B a) :=
  Leaves.sep h (by rintro _ ⟨i,_,rfl⟩;omega)

theorem marked (h : Bound I H B) (p : I a) (q : I b)
    (u : x∈w) (v : y∈w) (e : x≠y) :
    b∈maxima (Path (fan w B a) H) (w.map (mark B y b)) ↔ ¬Reach H a b := by
  classical
  have lt := h.visible b q
  simp only [maxima,List.mem_filter,List.mem_eraseDups,decide_eq_true_eq]
  constructor
  · rintro ⟨_,t⟩ ⟨n,r⟩
    have s := t _ (List.mem_map_of_mem u)
    rw [mark,ite_eq_right e] at s
    exact s (by omega) ⟨n+1,.step ⟨x,u,rfl⟩ (by simp [fan]) (.old r)⟩
  intro z
  refine ⟨List.mem_map.mpr ⟨y,v,by simp [mark]⟩,?_⟩
  rintro i hi ne ⟨n,r⟩
  obtain ⟨j,jw,rfl⟩ := List.mem_map.mp hi
  by_cases l : j=y
  · simp [mark,l] at ne
  rw [mark,ite_eq_right l] at r
  rcases (branch (fanSep h) ⟨j,jw,rfl⟩).mp r with ⟨t,_⟩|⟨i,d,k,r,_⟩
  · omega
  obtain rfl := List.mem_singleton.mp d
  exact z ⟨k,(fromOld (fanSep h) p).mp r⟩

theorem reach (h : Bound I H B) (g : Bound I G B) (m : Mixed w)
    (s : Seen I H G w) : Leaves.ReachEq I H G := by
  obtain ⟨x,u,y,v,z⟩ := m
  intro a b p q
  have t := (s (fan w B a) (fanLegal p) (fanSep h) (fanSep g) (mark B y b) ?_ ?_).1
  · have r := marked h p q u v z
    rw [t,marked g p q u v z] at r
    exact ⟨fun t => Classical.byContradiction fun b => r.mp b t,
      fun t => Classical.byContradiction fun b => r.mpr b t⟩
  · have := h.visible b q
    intro i _ j _ e
    unfold mark at e
    split at e <;> split at e <;> omega
  intro i hi
  obtain ⟨j,jw,rfl⟩ := List.mem_map.mp hi
  unfold mark
  split
  · exact .inl q
  exact .inr ⟨j,jw,rfl⟩

#print axioms marked
#print axioms reach
end HistoryShape
end Envelope
