import RewardWeight
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

namespace PairwiseCost
open Unary Alternating
variable {vs : List Nat} {f : Energy} {i j : Nat} {x y : Bits} {ss : List Site}

variable {D : SetList} {v s : Bits}

namespace Triples
variable {k n : Nat} {us : List Nat} {g : Energy}

variable {es : Graph} {A B e : SetList}

namespace Rewards
open Adaptive
variable {ls : SetList} {c : Int}

theorem lower {p : Plan} (d : es.flatten.Nodup) (h : Valid (priceOf c es) p) :
    weight es ≤ leaves p := by
  induction p generalizing c es with
  | leaf => rw [atLeaf d h];exact Nat.le_refl _
  | ask i l r a b =>
    rw [Valid,trimLaw d,trimLaw d] at h
    exact Nat.le_trans (division d i).1 (Nat.add_le_add
      (a ((residualGroups ..).nodup d) h.1) (b ((residualGroups ..).nodup d) h.2))

theorem keepCover (h : Cover es us) (i : Nat) (b : Bool) :
    Cover (trim i b es) us := by
  induction es with
  | nil => simp [trim,Cover]
  | cons e es ih =>
    have t := ih (fun a m => h a (List.mem_cons_of_mem _ m))
    obtain ⟨j,k,m⟩ := h e List.mem_cons_self
    intro a p
    rw [trim] at p
    split at p
    · split at p
      · rcases List.mem_cons.mp p with rfl|q
        · exact ⟨j,k,List.erase_sublist.subset.trans m⟩
        exact t a q
      exact t a p
    rcases List.mem_cons.mp p with rfl|q
    · exact ⟨j,k,m⟩
    exact t a q

theorem forkOrStop (h : Cover es us) :
    Cover es [] ∨ ∃ i∈us, Live es i := by
  by_cases e : ∃ i∈us, Live es i
  · exact .inr e
  left
  intro a m
  obtain ⟨i,j,p⟩ := h a m
  by_cases b : 2<a.length
  · refine ⟨i,j,fun k r => ?_⟩
    have s : k∉us := fun z => e ⟨k,z,a,m,r,b⟩
    have u := p r
    simpa [s] using u
  match a with
  | [] => exact ⟨0,0,List.nil_subset _⟩
  | [u] => exact ⟨u,u,by simp⟩
  | [u,w] => exact ⟨u,w,List.Subset.refl _⟩
  | _::_::_::_ => simp at b

theorem optimal (d : es.flatten.Nodup) (h : Cover es us) (c : Int) :
    ∃ p, allowed us p ∧ Valid (priceOf c es) p ∧ leaves p=weight es := by
  suffices ∀ n, ∀ es : Graph, es.flatten.Nodup → Cover es us → weight es=n →
      ∀ c, ∃ p, allowed us p ∧ Valid (priceOf c es) p ∧ leaves p=weight es from
    this _ _ d h rfl c
  intro n
  induction n using Nat.strongRecOn with
  | ind n ih =>
    rintro es d h rfl c
    rcases forkOrStop h with u|⟨i,m,q⟩
    · have a : Ready (priceOf c es) := by
        have z : residual (priceOf c es) [] ones=priceOf c es := by
          funext x
          rw [residual,show force [] ones x=x by funext j;simp [force]]
        rw [← z,readyLaw,onesLaw]
        exact u
      exact ⟨.leaf,trivial,a,(atLeaf d a).symm⟩
    have e := (division d i).2 q
    have := positive (trim i true es)
    have := positive (trim i false es)
    obtain ⟨l,a,b,u⟩ := ih (weight (trim i false es)) (by omega) _
      ((residualGroups ..).nodup d) (keepCover h i false) rfl (c+offset i false es)
    obtain ⟨r,g,y,w⟩ := ih (weight (trim i true es)) (by omega) _
      ((residualGroups ..).nodup d) (keepCover h i true) rfl (c+offset i true es)
    refine ⟨.ask i l r,⟨m,a,g⟩,?_,by rw [leaves,u,w,e]⟩
    rw [Valid,trimLaw d,trimLaw d]
    exact ⟨b,y⟩

#print axioms optimal
end Rewards
end Triples
end PairwiseCost
end Residual
end Alignment
end CutModel
