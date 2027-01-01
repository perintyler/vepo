import OrderTags
namespace Envelope
namespace OrderedDepth
open RankedFork
variable {ids w xs ys zs bs : Word} {a b i j x y c n m B d k e T : Nat} {q : Test} {v : Bool}

structure Layout (ids xs bs : Word) : Prop where
  sorted : bs.Pairwise (· < ·)
  listed : ∀ b∈bs, Label ids b
  covers : ∀ i∈xs, tag ids i∈bs

theorem layout : Layout ids xs (keys ids) :=
  ⟨grid.1,fun _ m => (grid.2 _).mp m,fun _ _ => (grid.2 _).mpr valid.1⟩

def size (ids xs : Word) (b : Nat) := (xs.filter fun i => tag ids i == b).length
def sizes (ids xs bs : Word) := bs.map (size ids xs)
def used (ids xs bs : Word) := bs.filter (fun b => size ids xs b != 0)

theorem positive : b∈used ids xs bs ↔ b∈bs ∧ ∃ i∈xs, tag ids i=b := by
  rw [used,List.mem_filter,bne_iff_ne,←Nat.pos_iff_ne_zero,size,List.length_pos_iff]
  constructor
  · rintro ⟨m,h⟩
    obtain ⟨i,u⟩ := List.exists_mem_of_ne_nil _ h
    exact ⟨m,i,by simpa using List.mem_filter.mp u⟩
  rintro ⟨m,i,u,r⟩
  exact ⟨m,List.length_pos_iff.mp (List.length_pos_of_mem
    (List.mem_filter.mpr ⟨u,beq_iff_eq.mpr r⟩))⟩

theorem length : (occupied (sizes ids xs bs)).length=(used ids xs bs).length := by
  simp [occupied,sizes,List.filter_map,used,Function.comp_def]

theorem flatLaw (g : Layout ids xs bs) : Flat ids xs ↔ (used ids xs bs).length≤1 := by
  constructor
  · intro h
    by_cases z : xs=[]
    · rw [used,List.filter_eq_nil_iff.mpr (by simp [z,size])];simp
    obtain ⟨i,t⟩ := List.exists_mem_of_ne_nil _ z
    have u : used ids xs bs ⊆ [tag ids i] := by
      intro a m
      obtain ⟨_,j,s,rfl⟩ := positive.mp m
      exact List.mem_singleton.mpr (tagLaw.mpr (fun q v => h q v _ s _ t))
    have d : (used ids xs bs).Nodup := List.nodup_iff_pairwise_ne.mpr
      (List.Pairwise.imp (fun h => Nat.ne_of_lt h) (g.sorted.filter _))
    exact d.length_le_of_subset u
  intro b q c i m j n
  have v : ∀ x∈xs, tag ids x∈used ids xs bs := fun x u =>
    positive.mpr ⟨g.covers x u,x,u,rfl⟩
  have p := v _ m
  have t := v _ n
  apply tagLaw.mp _ q c
  cases e : used ids xs bs with
  | nil => rw [e] at p;contradiction
  | cons a ys =>
    rw [e,List.length_cons] at b
    have : ys=[] := List.eq_nil_of_length_eq_zero (by omega)
    subst ys
    rw [e,List.mem_singleton] at p t
    exact p.trans t.symm

theorem leafLaw (g : Layout ids xs bs) :
    Leaf k (sizes ids xs bs) ↔ Flat ids xs ∧ xs.length≤k+1 := by
  rw [Leaf,length,←flatLaw g]
  constructor
  · rintro ⟨t,h⟩
    refine ⟨t,?_⟩
    by_cases z : xs=[]
    · simp [z]
    obtain ⟨i,u⟩ := List.exists_mem_of_ne_nil _ z
    have e : size ids xs (tag ids i)=xs.length := by
      rw [size,List.filter_eq_self.mpr (fun x m => beq_iff_eq.mpr
        (tagLaw.mpr (fun q c => t q c _ m _ u)))]
    exact h _ (List.mem_map.mpr ⟨_,g.covers i u,e⟩)
  rintro ⟨t,h⟩
  refine ⟨t,?_⟩
  intro y p
  obtain ⟨b,_,rfl⟩ := List.mem_map.mp p
  exact Nat.le_trans (List.length_filter_le ..) h

#print axioms flatLaw
#print axioms leafLaw
end OrderedDepth
end Envelope
