import AttachLoss
namespace Envelope
namespace Attached
open Prune Leaves
variable {I : Nat → Prop} {H G : Row} {B s a x y c n k m T : Nat} {w : Word} {E : Extension}

variable {R : FilterWord} {F Gaps : Ask I B → Prop}

def Fits (R : FilterWord) (H : Row) (F report : Ask I B → Prop) :=
  ∀ q, ¬F q → (answer R H q ↔ report q)

theorem possible :
    (∃ report, Fits R H F report ∧ Fits R G Gaps report) ↔
      TestsOn R (fun q => ¬F q ∧ ¬Gaps q) H G := by
  classical
  constructor
  · rintro ⟨_,l,r⟩ q ⟨a,b⟩
    exact (l q a).trans (r q b).symm
  intro p
  refine ⟨fun q => if F q then answer R G q else answer R H q,
    fun q t => by simp [t],?_⟩
  intro q s
  by_cases t : F q
  · simp [t]
  simpa [t] using (p q ⟨t,s⟩).symm

def Corrects (I : Nat → Prop) (B : Nat) (R : FilterWord)
    (permit : (Ask I B → Prop) → Prop) :=
  ∀ H G, Bound I H B → Bound I G B → ∀ F Gaps, permit F → permit Gaps →
    ∀ report, Fits R H F report → Fits R G Gaps report → Pure I H G

theorem criterion (permit : (Ask I B → Prop) → Prop) :
    Corrects I B R permit ↔
      ∀ H G, Bound I H B → Bound I G B → ¬Pure I H G →
        ∀ F Gaps, permit F → permit Gaps →
          ∃ q, ¬F q ∧ ¬Gaps q ∧ ¬ (answer R H q ↔ answer R G q) := by
  classical
  constructor
  · intro d H G h g ne F Gaps l r
    apply Classical.byContradiction
    intro no
    have t : TestsOn R (fun q => ¬F q ∧ ¬Gaps q) H G := by
      rintro q ⟨a,b⟩
      exact Classical.byContradiction (fun n => no ⟨q,a,b,n⟩)
    obtain ⟨report,x,y⟩ := possible.mpr t
    exact ne (d H G h g F Gaps l r report x y)
  intro p H G h g F Gaps l r report x y
  apply Classical.byContradiction
  intro ne
  obtain ⟨q,a,b,n⟩ := p H G h g ne F Gaps l r
  exact n ((x q a).trans (y q b).symm)

theorem corrects (u : Keeps R) :
    Corrects I B R (fun F => Eventual (fun q => ¬F q)) := by
  intro H G h g F Gaps l r report x y
  exact (survive h g u (intersect l r)).mp (possible.mp ⟨report,x,y⟩)

theorem lost (u : Keeps R) :
    ¬ Corrects Fork.V 3 R (fun F => ∀ q, F q ↔ ¬Narrow q.extension 1) := by
  intro p
  obtain ⟨q,t,_,n⟩ := (criterion _).mp p _ _ Fork.hb Fork.gb Fork.gap
    (fun q => ¬Narrow q.extension 1) (fun q => ¬Narrow q.extension 1)
    (fun _ => Iff.rfl) (fun _ => Iff.rfl)
  exact n ((Fork.sharp u).1 q (Classical.byContradiction t))

#print axioms criterion
#print axioms corrects
#print axioms lost
end Attached
end Envelope
