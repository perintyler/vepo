import FindWinner
namespace Envelope
namespace Winners
open Counts Copies Residual
variable {xs ys u v w : Word} {x i j B : Nat} {I : Nat → Prop} {H : Row}
variable {T : Table} {ids targets : Word}

def suffix (u w : Word) : Word :=
  match u with
  | [] => w
  | x::v => suffix v w ++ w.erase x

def findSuffix (T : Table) (ids targets u : Word) (i : Nat) :=
  (findWord T ids targets u i).map (suffix u)

theorem pad (o : Over I w) (p : Picks H w i) (s : u ⊆ w) :
    Over I (suffix u w) ∧ Picks H (u++suffix u w) i := by
  induction u with
  | nil => exact ⟨o,p⟩
  | cons x u ih =>
    have m : x ∈ w := s (by simp)
    obtain ⟨t,q⟩ := ih (fun _ h => s (List.mem_cons_of_mem _ h))
    have a := (MaxKey.permPick (List.perm_cons_erase m)).mp p
    have e : (x :: (w.erase x) ++ (u++suffix u w)).Perm
        (x :: (u++suffix u w) ++ (w.erase x)) := List.Perm.cons x List.perm_append_comm
    refine ⟨overAppend t (fun _ h => o _ (List.erase_subset h)),?_⟩
    simpa only [suffix,List.cons_append,List.append_assoc] using (MaxKey.permPick e).mp (both a q)

theorem witness (h : Valid H I T) (a : Listed I H ids targets)
    (e : findSuffix T ids targets u i = some w) :
    Over I w ∧ Picks H (u++w) i := by
  obtain ⟨v,t,rfl⟩ := Option.map_eq_some_iff.mp e
  obtain ⟨r,s,p⟩ := correct h a t
  exact pad r p s

theorem impossible (h : Valid H I T) (a : Listed I H ids targets) (o : Over I u) :
    findSuffix T ids targets u i = none ↔ ∀ w, Over I w → ¬ Picks H (u++w) i := by
  constructor
  · intro t w r p
    obtain ⟨z,e⟩ := existsWord h a o (i:=i) ⟨w,r,p⟩
    simp [findSuffix,e] at t
  intro t
  cases e : findSuffix T ids targets u i with
  | none => rfl
  | some w =>
    obtain ⟨r,p⟩ := witness h a e
    exact False.elim (t w r p)

#print axioms witness
#print axioms impossible
end Winners
end Envelope
