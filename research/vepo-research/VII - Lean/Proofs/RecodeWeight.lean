import RecodeForce
namespace Cache
namespace Recode
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare Cache.Support
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {J : Type} {L : List (Event X E) → Prop} {g : Label X E O}
  {r : X → J} {s : O} {k : K} {j : J} {c : Cap J} {x : X}

theorem choose {u : List K} (h : ∀ k∈u, ∃ x, Demand L x ∧ f x=k) :
    ∃ p : List X, p.map f=u ∧ ∀ x∈p, Demand L x := by
  induction u with
  | nil => exact ⟨[],rfl,by simp⟩
  | cons k u ih =>
    obtain ⟨x,d,rfl⟩ := h k (by simp)
    obtain ⟨p,rfl,b⟩ := ih (fun z a => h z (.tail _ a))
    exact ⟨x::p,rfl,by simp [d]; exact b⟩

theorem budget (z : ∀ x∈p, c.weight (r x) ≤ dst.weight (f x)) :
    (pack r p).Nodup ∧ (pack r p).length ≤ (p.map f).length ∧
      ((pack r p).map c.weight).sum ≤ ((p.map f).map dst.weight).sum := by
  induction p with
  | nil => simp [pack]
  | cons x xs ih =>
    have b := z x (by simp)
    have q := ih (fun y u => z y (.tail _ u))
    simp only [pack]
    split <;> simp only [List.nodup_cons,List.length_cons,List.map_cons,List.sum_cons]
    · exact ⟨q.1,by omega,by omega⟩
    · exact ⟨⟨by assumption,q.1⟩,by omega,by omega⟩

theorem space (a : Merges L f r) (n : dst.entries≤c.entries) (b : dst.bytes≤c.bytes)
    (z : ∀ x, Demand L x → c.weight (r x) ≤ dst.weight (f x))
    (h : Space (Edges L g f) dst) : Space (Edges L g r) c := by
  intro t
  obtain ⟨p,e,u⟩ := Recode.choose (u:=least h t) (fun _ m =>
    owns ((Obligation.mem h).mp m))
  have v := Obligation.fits h t
  rw [← e] at v
  obtain ⟨nd,slots,w⟩ := budget (p:=p) (fun x m => z x (u x m))
  refine ⟨pack r p,⟨nd,Nat.le_trans slots (Nat.le_trans v.2.1 n),
    Nat.le_trans w (Nat.le_trans v.2.2 b)⟩,?_⟩
  intro j m
  obtain ⟨x,d,rfl,l⟩ := supply a m
  have y := (Obligation.mem h).mpr l
  rw [← e] at y
  obtain ⟨v,q,i⟩ := List.mem_map.mp y
  exact Cache.mem.mpr ⟨v,q,a x d v (success (u v q)) i⟩

#print axioms choose
#print axioms budget
#print axioms space
end Recode
end Cache
