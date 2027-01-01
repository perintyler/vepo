import BranchAugmentNeed
namespace Envelope
namespace HistoryBranchAugment
open HistoryBranchCorpus HistoryBranchEdge HistoryBranchMask HistoryBranchLocal HistoryBranchTest HistoryBranchJoint HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

variable {n : Nat} {s t g : Pattern n} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat} {w : Word}

variable {R : Type} {f : Pattern n → Word → R} {ws : List Word} {u v : Pattern n}
variable {A : Pattern n → Prop} {j : Fin n}

variable {k : Fin n} {l : List (Fin n)} {d : Nat}

open Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence
  Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder
  Cache.Compile Cache.BudgetCompare
variable {E O U : Type} {ts : List (List (Event (Pattern n) E))}

variable {D : List (Pattern n)} {rawOnly : Bool}

theorem sufficient (h : ∀ t, Must rawOnly (Numbering.hits ts) t → t∈entries ts) :
    Supported rawOnly ts := by
  unfold Supported
  split
  · next z => exact fun x p t r => h t ⟨x,p,.inl ⟨r,.inl z⟩⟩
  refine ⟨fun x p t r a => h t ⟨x,p,.inl ⟨r,.inr a⟩⟩,?_⟩
  intro s m i
  by_cases z : Other (Numbering.hits ts) i
  · obtain ⟨x,p,j,d,v⟩ := z
    have a : Above x (toggled x i) :=
      .inr ⟨j,v,by simp [toggled,d,v]⟩
    exact ⟨x,p,h _ ⟨x,p,.inl ⟨.inl ⟨i,rfl⟩,.inr a⟩⟩⟩
  exact ⟨s,m,h _ ⟨s,m,.inr ⟨i,rfl,z⟩⟩⟩

theorem exact : Supported rawOnly ts ↔
    ∀ t, Must rawOnly (Numbering.hits ts) t → t∈entries ts :=
  ⟨fun h _ => forced h,sufficient⟩

open HistoryGroupPanel

def swapBit (s t : Pattern n) :=
  (List.finRange n).any (fun i => s i && !(t i)) &&
    (List.finRange n).any (fun i => !(s i) && t i)

def together (s t : Pattern n) := (List.finRange n).any fun i => s i && t i

def outsideBit (D : List (Pattern n)) (i : Fin n) :=
  D.any fun x => (List.finRange n).any fun j => j != i && x j

def change (s t : Pattern n) (i : Fin n) := HistoryGroupPanel.pack t == HistoryGroupPanel.pack (toggled s i)

theorem swapLaw : swapBit s t=true ↔ Swap s t := by simp [swapBit,Swap]

theorem outsideLaw : outsideBit D i=true ↔ Other D i := by simp [outsideBit,Other]

theorem togetherLaw : together s t=true ↔ ∃ i, s i=true ∧ t i=true := by simp [together]

theorem changeLaw : change s t i=true ↔ t=toggled s i := by simp [change,packed]

#print axioms sufficient
#print axioms exact
#print axioms swapLaw
#print axioms outsideLaw
#print axioms togetherLaw
#print axioms changeLaw
end HistoryBranchAugment
end Envelope
