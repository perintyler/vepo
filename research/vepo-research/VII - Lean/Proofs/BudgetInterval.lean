import BudgetCorner
namespace Cache
namespace BudgetRange
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {A B D : Type} {R : Moves A K E} {T : Moves B K D}
  {i : A → Prop} {j : B → Prop} {c : Cap K} {w v : List K}
variable {lo hi d : K → Nat} {m : Nat}

def Admits (m : Nat) (lo hi : K → Nat) (c : Cap K) :=
  m ≤ c.bytes ∧ Inside lo hi c.weight

def Implication (m : Nat) (lo hi : K → Nat) (R : Moves A K E) (i : A → Prop)
    (T : Moves B K D) (j : B → Prop) :=
  ∀ c, Admits m lo hi c → Can R i c → Can T j c

def Probes (m : Nat) (lo hi : K → Nat) (R : Moves A K E) (i : A → Prop)
    (T : Moves B K D) (j : B → Prop) :=
  ∀ c, Admits m lo hi c →
    (c.weight=lo ∨ ∃ t w, List.Nodup w ∧ (∀ k∈w, Forced T t k) ∧
      c.weight=tip lo hi w ∧ c.bytes=mass hi w-1) →
    Can R i c → Can T j c

def Dominance (m : Nat) (lo hi : K → Nat) (R : Moves A K E) (T : Moves B K D) :=
  ∀ t w, List.Nodup w → (∀ k∈w, Forced T t k) → m < mass hi w →
    ∃ s v, List.Nodup v ∧ (∀ k∈v, Forced R s k) ∧ Pays lo hi w v

theorem slots (a : Can R i c) (z : Admits m lo hi c) (h : Probes m lo hi R i T j) :
    Slots 0 R i T j := by
  intro n q
  let d : Cap K := ⟨n,c.bytes,c.weight⟩
  have u : Can R i d := by
    obtain ⟨v,g⟩ := a
    obtain ⟨p,y,r⟩ := Obligation.law.mp q
    refine Obligation.law.mpr ⟨p,y,fun s => ?_⟩
    have b := Obligation.fits r s
    have x := shrink (g.2.1 s) b.1 (fun _ k => must g ((Obligation.mem r).mp k))
    exact ⟨_,⟨b.1,b.2.1,x.2.2⟩,fun _ => (Obligation.mem r).mpr⟩
  let e : Cap K := ⟨n,c.bytes,lo⟩
  have ok : Admits m lo hi e := ⟨z.1,fun k =>
    ⟨Nat.le_refl _,Nat.le_trans (z.2 k).1 (z.2 k).2⟩⟩
  apply free (c:=e)
  apply h e ok (.inl rfl)
  apply BudgetOrder.lift u
  intro l b
  exact ⟨b.1,b.2.1,Nat.le_trans (monotone (fun k _ => (z.2 k).1)) b.2.2⟩

theorem necessity (a : Can R i c) (z : Admits m lo hi c) (h : Probes m lo hi R i T j) :
    Dominance m lo hi R T := by
  classical
  intro t w b sub costly
  apply Classical.byContradiction
  intro no
  let d : Cap K := ⟨c.entries,mass hi w-1,tip lo hi w⟩
  have ok : Admits m lo hi d := ⟨by change m ≤ mass hi w-1;omega,insideTip z.2 w⟩
  have u : Can R i d := by
    obtain ⟨p,y,r⟩ := Obligation.law.mp a
    refine Obligation.law.mpr ⟨p,y,fun s => ?_⟩
    have x := Obligation.fits r s
    have req := fun k => (show k∈least r s → Forced R s k from (Obligation.mem r).mp)
    refine ⟨least r s,⟨x.1,x.2.1,?_⟩,fun _ => (Obligation.mem r).mpr⟩
    have l : mass (tip lo hi w) (least r s) < mass (tip lo hi w) w :=
      Nat.lt_of_not_ge (fun ge => no ⟨s,_,x.1,req,(corner x.1 b).mp ge⟩)
    rw [high] at l
    change mass (tip lo hi w) _ ≤ mass hi w-1
    omega
  obtain ⟨v,g⟩ := h d ok (.inr ⟨t,w,b,sub,rfl,rfl⟩) u
  have l := (shrink (g.2.1 t) b (fun _ p => must g (sub _ p))).2.2
  change mass (tip lo hi w) w ≤ mass hi w-1 at l
  rw [high] at l
  omega

#print axioms slots
#print axioms necessity
end BudgetRange
end Cache
