import EndCover
namespace EndTrim
open scoped Classical
variable {X : Type} {R : X → Nat → Nat → Prop} {x : X} {i j a b : Nat}

variable {d h k n : Nat} {ms ns : List Bool} {w u v : Word}

variable {q g : Nat}

def retain (ms : Word) (q : Nat) (w : Word) :=
  relation ms q w 0 (2*q) ∧ relation ms q w (2*q) 0 ∧
  ¬∃ i j, i<2*q ∧ j<2*q ∧ i+j=2*q ∧ i%2=0 ∧ relation ms q w i j

theorem sandwich (e : a+1=2*q) :
    (Both (relation ms q) a a w → retain ms q w) ∧
    (retain ms q w → ¬Both (relation ms q) a a w → w∈cover ms q) := by
  unfold Both
  rw [e]
  constructor
  · rintro ⟨l,r,x⟩
    refine ⟨l,r,?_⟩
    rintro ⟨i,j,h,y,_,_,m⟩
    exact x ⟨i,j,by omega,by omega,m⟩
  rintro ⟨l,r,x⟩ z
  have t : Feasible (relation ms q) a a w :=
    Classical.byContradiction fun b => z ⟨l,r,b⟩
  obtain ⟨i,j,h,y,m⟩ := t
  obtain ⟨d,v,s,p,b⟩ := instanceMask m
  have bad : i%2=1 ∨ 0<d := by
    apply Classical.byContradiction
    intro f
    exact x ⟨i,j,by omega,by omega,by omega,by omega,m⟩
  refine List.mem_flatMap.mpr ⟨(d,v),covered p,List.mem_flatMap.mpr
    ⟨i,List.mem_range.mpr (by omega),?_⟩⟩
  simp only [stray,ite_eq_left (And.intro (show i+d≤2*q by omega) bad),
    show 2*q-(i+d)=j by omega]
  exact cubeLaw.mpr (takeMeet (baseBelow l r) b)

theorem difference {s t : X → Prop} (xs ys : List X) (a : xs.Nodup)
    (b : ∀ x, (s x → t x) ∧ (t x → ¬s x → x∈ys)) :
    0≤hits xs t-hits xs s ∧ hits xs t-hits xs s≤ys.length := by
  have z : hits xs t-hits xs s=hits xs (fun x => t x ∧ ¬s x) := by
    clear a
    induction xs with
    | nil => rfl
    | cons x xs ih =>
      have := (b x).1
      simp only [step]
      grind
  rw [z,hits]
  refine ⟨by omega,Int.ofNat_le.mpr (List.Nodup.length_le_of_subset (List.Pairwise.filter _ a) ?_)⟩
  intro x h
  obtain ⟨_,m⟩ := List.mem_filter.mp h
  have m := @of_decide_eq_true (t x ∧ ¬s x) (Classical.propDecidable _) m
  exact (b x).2 m.1 m.2

#print axioms sandwich
end EndTrim
