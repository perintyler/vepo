import BudgetBounded
namespace Cache
namespace BudgetOrder
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {A B D : Type} {R : Moves A K E} {T : Moves B K D}
  {i : A → Prop} {j : B → Prop} {c : Cap K} {w v : List K}
variable {m b : Nat}

def Shared (R : Moves A K E) (T : Moves B K D) :=
  ∀ t k, Forced T t k → ∃ s, Forced R s k

theorem shared (r : Shared R T) (z : m < b*2) :
    Transfers R i T j ↔ Bounded m b R i T j := by
  constructor
  · exact fun h d _ _ => h d
  intro h
  apply BudgetOrder.law.mpr
  rintro ⟨d,a⟩
  obtain ⟨clean,cold,cap⟩ := Obligation.law.mp ((restricted.mp h).1 _ (zero m a))
  refine ⟨⟨clean,cold⟩,fun t => ?_⟩
  have q := fun k => (show k ∈ least cap t ↔ Forced T t k from Obligation.mem cap)
  have u := (Obligation.fits cap t).1
  generalize least cap t = w at q u
  match w with
  | [] =>
    left
    intro k y
    exact List.not_mem_nil ((q k).mpr y)
  | [k] =>
    obtain ⟨s,l⟩ := r t k ((q k).mp (by simp))
    refine .inr ⟨s,fun x v => ?_⟩
    have e := List.mem_singleton.mp ((q x).mpr v)
    exact e.symm ▸ l
  | k::x::w =>
    obtain ⟨s,l⟩ := coverLarge a h t _ u (fun k => (q k).mp)
      (Nat.lt_of_lt_of_le z (Nat.mul_le_mul_left b (by simp)))
    exact .inr ⟨s,fun y v => l y ((q y).mpr v)⟩

theorem origin {t : B} {k : K} (v : Forced T t k) : ∃ s y, T s (.ok k,true) y := by
  induction v with
  | hit e => exact ⟨_,_,e⟩
  | back _ _ _ ih => exact ih

theorem sameEvents (L : List (Event X E) → Prop) (g : Label X E A) (h : Label X E B)
    (f : X → K) : Shared (Edges L g f) (Edges L h f) := by
  intro t k a
  obtain ⟨_,_,q,e,v,u,_,w,_⟩ := origin a
  exact ⟨_,.hit ⟨q,e,v,u,rfl,w,rfl⟩⟩

theorem sameCorpus {L : List (Event X E) → Prop} {g : Label X E A} {h : Label X E B}
    (z : m < b*2) :
    Preserves L f g h ↔ Bounded m b (Edges L g f) (Init L g) (Edges L h f) (Init L h) := by
  simp only [Preserves,Obligation.extend]
  exact shared (sameEvents L g h f) z

#print axioms shared
#print axioms origin
#print axioms sameEvents
#print axioms sameCorpus
end BudgetOrder
end Cache
