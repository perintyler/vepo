import LinkPerm
namespace Envelope
namespace HistoryDirect
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero

def Supplied (Q : Policy) (w : Word) := ∃ u, Q u ∧ Direct u w

def Check (k : Nat) (Q P : Policy) :=
  HistoryZero.Needed k Q P ∧ ∀ w, P w → Mixed w → width w≤k → Supplied Q w

theorem rows (p : Mark w a b) (z : ¬Supplied Q w) :
    ∀ u, Q u → AtMost 0 (members w) (link w a b true) (link w a b false) u :=
  fun u t => unseen p (fun e => z ⟨u,t,e⟩)

theorem necessary (t : Tests k 0 n Q P) : Check k Q P := by
  refine ⟨needed t,?_⟩
  intro w q m l
  obtain ⟨a,x,b,y,e⟩ := m
  have p : Mark w a b := ⟨x,y,e⟩
  apply Classical.byContradiction
  intro z
  have r := t _ _ _ _ (HistoryInterface.capLaw.mpr l) (bound p true) (bound p false)
    (unit ..) (unit ..) (rows p z) _ q
  have u := HistoryZero.old (bound p true) (bound p false)
    (HistoryJoin.raise (Nat.zero_le n) r) id (fun _ _ _ _ d => d) (by simp [Over,members])
  rw [List.map_id] at u
  exact (change p).2 ((u.2.1 _).mp (change p).1)

theorem zero : Tests k 0 0 Q P ↔ Check k Q P := by
  refine ⟨necessary,fun t => ?_⟩
  by_cases a : k<2
  · exact trivialCap a
  intro I H G B b h g r s q w p
  by_cases z : Mixed w
  · have c := HistoryZero.observed t.1 (by omega) h g q p z
    by_cases u : k<width w
    · exact (wide h g b u z).mpr c
    obtain ⟨v,d,y⟩ := t.2 w p z (by omega)
    exact HistoryZero.sufficient c (transfer y z c (HistoryZero.old h g (q v d))) z
  exact (HistoryZero.alone h g z).mpr (units r s)

#print axioms rows
#print axioms necessary
#print axioms zero
end HistoryDirect
end Envelope
