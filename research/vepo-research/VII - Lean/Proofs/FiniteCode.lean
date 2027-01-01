import FiniteMass
namespace Envelope
namespace HistoryFinite
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis Transcript

theorem equivalentCode (m : Mixed w) (p : 0<v.length) (r : Ratio v w) :
    Equivalent (One (encode v)) (One w) := by
  have z : Mixed (encode v) := by
    apply sourceMixed (f:=decode v) _ m
    rw [restore]
    exact support (fun i => (r i).symm) p
  constructor
  · apply unitLaw.mpr
    apply (oneMatch m).mpr
    exact ⟨_,.inl rfl,z,decode v,by rwa [restore]⟩
  apply unitLaw.mpr
  apply (oneMatch z).mpr
  exact ⟨_,.inl rfl,m,fun x => v.idxOf x,push (fun i => (r i).symm) _⟩

def table (B : Nat) : Nat → List Word
  | 0 => [[]]
  | n+1 => []::(List.range B).flatMap fun x => (table B n).map fun w => x::w

theorem inside (p : w.length≤n) (h : ∀ x∈w, x<B) : w∈table B n := by
  induction n generalizing w with
  | zero => simp at p;simp [p,table]
  | succ n ih =>
    cases w with
    | nil => simp [table]
    | cons x w =>
      rw [table]
      exact List.mem_cons_of_mem _ (List.mem_flatMap.mpr
        ⟨x,List.mem_range.mpr (h x (by simp)),List.mem_map.mpr
          ⟨w,ih (by simpa using p) (fun y t => h y (List.mem_cons_of_mem _ t)),rfl⟩⟩)

theorem codeIn (l : v.length≤B) : encode v∈table B B := by
  apply inside
  · simpa [encode] using l
  exact fun _ p => Nat.lt_of_lt_of_le (small p) l

open Classical in
noncomputable def panel (P : Policy) (B : Nat) :=
  (table B B).filter fun v => decide (Implies P (One v))

theorem chosen : w∈panel P B ↔ w∈table B B ∧ Implies P (One w) := by
  classical
  simp [panel]

theorem compress (s : Short P B) : Equivalent (listed (panel P B)) P := by
  constructor
  · apply localLaw.mpr
    intro w p
    by_cases m : Mixed w
    · obtain ⟨v,t,l,r⟩ := s w p m
      obtain ⟨a,d⟩ := equivalentCode m t r
      have c := compose (Q:=P) (includeAll (P:=One w) (by simp [HistoryAtom.One,p])) d
      exact compose (includeAll (by simpa [HistoryAtom.One,listed] using chosen.mpr ⟨codeIn l,c⟩)) a
    exact trivialUnit m
  exact localLaw.mpr fun _ p => (chosen.mp p).2

#print axioms equivalentCode
#print axioms codeIn
#print axioms compress
end HistoryFinite
end Envelope
