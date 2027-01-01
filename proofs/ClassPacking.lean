import ClassMatching
namespace Envelope
namespace Classes
open PairOracle FixedLoss
variable {Q R α : Type} {m a b i j k n : Nat} {ps : List Pair} {xs ys : Word} {F : Nat → α}

theorem construct (h : Matching F xs k) (d : xs.Nodup) (s : Inside m xs) :
    ∃ ps, Live m F xs ps ∧ ps.length=packed xs.length k := by
  induction h with
  | @stop xs =>
    obtain ⟨⟨v,g⟩,e⟩ := Guaranteed.suiteLaw xs s
    refine ⟨_,⟨v,fun i p j q b => g _ p _ q (by grind)⟩,?_⟩
    simpa [packed] using e
  | @step xs i j k p q u t h ih =>
    have a : Inside m (delete xs i j) := fun _ g => s _ ((rest d).mp g).2.2
    have b : Inside m [i,j] := by
      intro x v
      simp at v
      rcases v with rfl|rfl
      · exact s _ p
      exact s _ q
    have y : Live m F [i,j] [(i,j)] := by
      refine ⟨two i j 1,?_⟩
      intro x v z w
      simp at v w
      grind
    obtain ⟨ps,c,g⟩ := ih ((d.erase i).erase j) a
    have f := combine b a y c
    have l : xs ⊆ [i,j]++delete xs i j := by
      intro r e
      simp [rest d];grind
    refine ⟨_,⟨fun _ m => f.1 _ (l m),fun _ v _ w => f.2 _ (l v) _ (l w)⟩,?_⟩
    have := length d p q u
    rw [List.length_append,g]
    simp only [List.length_cons,List.length_nil,packed]
    omega

def Light (xs : Word) (ps : List Pair) := xs.filter (fun i => hits i ps == 1)

theorem thin (d : xs.Nodup) (t : ¬∃ p ∈ ps, ∃ i ∈ Light xs ps, ∃ j ∈ Light xs ps,
    i≠j ∧ Guaranteed.touched i p ∧ Guaranteed.touched j p) :
    (Light xs ps).length ≤ ps.length := by
  classical
  let tag := fun p => if h : ∃ i ∈ Light xs ps, Guaranteed.touched i p then h.choose else 0
  have u : Light xs ps ⊆ ps.map tag := by
    intro i v
    have z : hits i ps=1 := beq_iff_eq.mp (List.mem_filter.mp v).2
    obtain ⟨p,r,b⟩ := Guaranteed.found z
    have y : ∃ i ∈ Light xs ps, Guaranteed.touched i p := ⟨i,v,b⟩
    obtain ⟨g,w⟩ := y.choose_spec
    refine List.mem_map.mpr ⟨p,r,?_⟩
    simp only [tag,dite_eq_left y]
    exact Classical.byContradiction fun e => t ⟨p,r,_,g,i,v,e,w,b⟩
  have v : (Light xs ps).Nodup := List.Nodup.sublist List.filter_sublist d
  simpa using v.length_le_of_subset u

#print axioms construct
end Classes
end Envelope
