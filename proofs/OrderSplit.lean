import OrderGroups
namespace Envelope
namespace OrderedDepth
open RankedFork
variable {ids w xs ys zs bs : Word} {a b i j x y c n m B d k e T : Nat} {q : Test} {v : Bool}

def Maps (ids bs : Word) (q : Test) (v : Bool) :=
  ∀ i, tag ids i∈bs → q i=v

theorem partitionKeys (p : bs.Pairwise (· < ·)) (a : Nat) :
    ∃ ys zs, bs=ys++zs ∧ (∀ b∈ys, b<a) ∧ (∀ b∈zs, a≤b) := by
  induction bs with
  | nil => exact ⟨[],[],rfl,by simp,by simp⟩
  | cons b bs ih =>
    obtain ⟨h,g⟩ := List.pairwise_cons.mp p
    by_cases m : b<a
    · obtain ⟨l,r,w,y,z⟩ := ih g
      refine ⟨b::l,r,by simp [w],?_,z⟩
      intro x t
      rcases List.mem_cons.mp t with rfl|u
      · exact m
      exact y _ u
    refine ⟨[],b::bs,rfl,by simp,?_⟩
    intro x t
    rcases List.mem_cons.mp t with rfl|u
    · omega
    have := h _ u
    omega

theorem toBins (g : Layout ids xs bs) (h : Cut ids q) :
    ∃ ys zs, bs=ys++zs ∧ Maps ids ys q false ∧ Maps ids zs q true := by
  rcases h with ⟨(_|_),rfl⟩|⟨a,m,rfl⟩
  · exact ⟨bs,[],by simp,by simp [Maps],by simp [Maps]⟩
  · exact ⟨[],bs,rfl,by simp [Maps],by simp [Maps]⟩
  obtain ⟨l,r,e,p,t⟩ := partitionKeys g.sorted (a+1)
  refine ⟨l,r,e,?_,?_⟩
  · intro i w
    have v := p _ w
    exact Bool.eq_false_iff.mpr (fun y => Nat.not_le_of_gt v ((threshold m).mp
      (of_decide_eq_true y)))
  intro i w
  exact decide_eq_true ((threshold m).mpr (t _ w))

theorem fromBins (g : Layout ids xs (ys++zs)) :
    ∃ q, Cut ids q ∧ Maps ids ys q false ∧ Maps ids zs q true := by
  cases zs with
  | nil => exact ⟨fun _ => false,.inl ⟨false,rfl⟩,by simp [Maps],by simp [Maps]⟩
  | cons b zs =>
    have v := g.listed b (List.mem_append.mpr (.inr List.mem_cons_self))
    obtain ⟨_,r,l⟩ := List.pairwise_append.mp g.sorted
    have left := fun i (u : i∈ys) => l i u b List.mem_cons_self
    rcases v with e|⟨a,m,rfl⟩
    · exact ⟨fun _ => true,.inl ⟨true,rfl⟩,fun _ t => by have := left _ t;omega,by simp [Maps]⟩
    refine ⟨RankedFork.high a,.inr ⟨a,m,rfl⟩,?_,?_⟩
    · intro i w
      exact Bool.eq_false_iff.mpr (fun y => Nat.not_le_of_gt (left _ w)
        ((threshold m).mp (of_decide_eq_true y)))
    intro i w
    apply decide_eq_true
    apply (threshold m).mpr
    rcases List.mem_cons.mp w with e|p
    · omega
    exact Nat.le_of_lt ((List.pairwise_cons.mp r).1 _ p)

#print axioms toBins
#print axioms fromBins
end OrderedDepth
end Envelope
