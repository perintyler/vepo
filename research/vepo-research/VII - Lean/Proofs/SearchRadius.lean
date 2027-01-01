import SearchLegality
namespace Comparator
namespace Search
open Transcript
variable {Q R S A B : Type} {m n b k e lo : Nat} {ds : List Nat}

open Envelope.Retry

def allowedTree (ds : List Nat) (p : Grid ds → Prop) (e k : Nat) :=
  ∃ t, legal p t ∧ ∀ x, Robust (answer ds x) x t e k

def allowedList (ds : List Nat) (p : Grid ds → Prop) (e k : Nat) :=
  ∃ qs, (∀ q∈qs, p q) ∧ survives ds e qs ∧ qs.length≤k

theorem treeBudget (bs : List Nat) (p : Grid (shape bs) → Prop) (e k : Nat) :
    allowedTree (shape bs) p e k ↔
      (∀ y∈batch (shape bs), p y) ∧ (bs.sum=0 ∨ bs.sum+e≤k) := by
  classical
  constructor
  · rintro ⟨t,h,r⟩
    refine ⟨?_,(adaptiveErasures bs e k).mp ⟨t,r⟩⟩
    have a : solves (shape bs) (burn e t) (k-e) := fun x => first (r x)
    intro y m
    obtain ⟨x,b⟩ := necessary a y m
    exact used _ (afterBurn h e) _ b
  rintro ⟨u,v⟩
  let d := origin (shape bs)
  let t := restrict p d (identify bs)
  refine ⟨repeatAsk d k t,afterRetry (restricted _ _ _) _ _,?_⟩
  intro x
  obtain ⟨a,b,c⟩ := success bs x
  obtain ⟨l,g⟩ := keep p (answer _ x) d (identify bs) (fun _ m => u _ (c m))
  have z := retry d t (answer _ x) k e (by unfold t;rw [g,b];omega)
  unfold t at z
  rw [l,a] at z
  exact z

theorem listBudget (ds : List Nat) (p : Grid ds → Prop) (e k : Nat) :
    allowedList ds p e k ↔ (∀ y∈batch ds, p y) ∧ ds.sum*(e+1)≤k := by
  classical
  constructor
  · rintro ⟨qs,u,r,l⟩
    refine ⟨?_,(fixedErasures ds e k).mp ⟨qs,r,l⟩⟩
    intro y m
    have := (copies qs).mp r y m
    exact u _ (List.count_pos_iff.mp (by omega))
  rintro ⟨u,v⟩
  obtain ⟨l,r⟩ := repeats (batch ds) e
  refine ⟨_,?_,(copies _).mpr r,by rw [l,size];exact v⟩
  intro q m
  obtain ⟨y,h,g⟩ := List.mem_flatMap.mp m
  exact (List.mem_replicate.mp g).2.symm ▸ u y h

theorem radius (bs : List Nat) (r e k : Nat) :
    (allowedTree (shape bs) (fun y => weight bs y≤r) e k ↔
      (∀ b∈bs, b≤r) ∧ (bs.sum=0 ∨ bs.sum+e≤k)) ∧
    (allowedList (shape bs) (fun y => weight bs y≤r) e k ↔
      (∀ b∈bs, b≤r) ∧ (shape bs).sum*(e+1)≤k) := by
  rw [treeBudget,listBudget,axisWeight]
  exact ⟨Iff.rfl,Iff.rfl⟩

#print axioms radius
end Search
end Comparator
