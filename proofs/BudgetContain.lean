import BudgetTest
namespace Cache
namespace BudgetOrder
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {A B D : Type} {R : Moves A K E} {T : Moves B K D}
  {i : A → Prop} {j : B → Prop} {c : Cap K} {w v : List K}

def Valid (R : Moves A K E) (i : A → Prop) := Clean R ∧ Cold R i

def Binary (R : Moves A K E) (i : A → Prop) (T : Moves B K D) (j : B → Prop) :=
  ∀ c, Simple c → Can R i c → Can T j c

theorem carry (d : Valid T j) (h : Contains R T) : Transfers R i T j := by
  intro c a
  obtain ⟨u,b⟩ := a
  refine Obligation.law.mpr ⟨d.1,d.2,?_⟩
  intro t
  rcases h t with z|⟨s,z⟩
  · exact ⟨[],by simp [Fits],fun k f => False.elim (z k f)⟩
  exact ⟨u s,b.2.1 _,fun k f => must b (z k f)⟩

theorem free (a : Can R i c) :
    Can R i ⟨c.entries,0,fun _ => 0⟩ := by
  obtain ⟨u,b,q,r⟩ := a
  refine ⟨u,b,fun s => ⟨(q s).1,(q s).2.1,?_⟩,r⟩
  simp
  induction u s <;> simp_all

theorem includeAll (a : Can R i c) (h : Binary R i T j) : Valid T j ∧ Contains R T := by
  classical
  obtain ⟨u,b⟩ := h _ (fun _ => Nat.zero_le _) (free a)
  obtain ⟨clean,cold,cap⟩ := Obligation.necessary b
  obtain ⟨_,_,fund⟩ := Obligation.law.mp a
  refine ⟨⟨clean,cold⟩,fun t => ?_⟩
  by_cases z : least cap t=[]
  · left
    intro k m
    have q := (Obligation.mem cap).mpr m
    rw [z] at q
    cases q
  right
  apply Classical.byContradiction
  intro no
  have ok : Can R i (probe c.entries (least cap t)) := by
    refine Obligation.law.mpr ⟨(Obligation.law.mp a).1,(Obligation.law.mp a).2.1,?_⟩
    intro s
    have v := Obligation.fits fund s
    refine ⟨least fund s,includes v.1 v.2.1 ?_,fun _ => (Obligation.mem fund).mpr⟩
    intro sub
    exact no ⟨s,fun _ m => (Obligation.mem fund).mp (sub ((Obligation.mem cap).mpr m))⟩
  obtain ⟨x,d⟩ := h _ (simple _ _) ok
  exact excludes z (shrink (d.2.1 t) (Obligation.fits cap t).1
    (fun _ v => must d ((Obligation.mem cap).mp v)))

#print axioms carry
#print axioms free
#print axioms includeAll
end BudgetOrder
end Cache
