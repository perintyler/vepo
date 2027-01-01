import ResidualCode
namespace Envelope
namespace Residual
open Prefix MaxKey Copies
variable {H : Row} {I : Nat → Prop} {u v w : Word} {c B : Nat}

theorem reserve (o : Over I w) (p : Picks H w c) (s : u ⊆ w) : Live H I u c := by
  induction u with
  | nil => exact ⟨w,o,p⟩
  | cons x u ih =>
    have m : x ∈ w := s (by simp)
    obtain ⟨z,t,q⟩ := ih (fun _ h => s (List.mem_cons_of_mem _ h))
    have a := (permPick (List.perm_cons_erase m)).mp p
    have e : (x :: (w.erase x) ++ (u++z)).Perm (x :: (u++z) ++ (w.erase x)) :=
      List.Perm.cons x List.perm_append_comm
    refine ⟨z++w.erase x,overAppend t (fun _ i => o _ (List.erase_subset i)),?_⟩
    simpa only [List.cons_append,List.append_assoc] using (permPick e).mp (both a q)

theorem support (o : Over I u) :
    Live H I u c ↔ ∃ w, Over I w ∧ u ⊆ w ∧ Picks H w c := by
  constructor
  · rintro ⟨w,t,p⟩
    exact ⟨_,overAppend o t,fun _ m => List.mem_append_left _ m,p⟩
  rintro ⟨w,t,s,p⟩
  exact reserve t p s

theorem fewer (o : Over I u) (s : v ⊆ u) (p : Live H I u c) : Live H I v c := by
  obtain ⟨w,t,r,q⟩ := (support o).mp p
  exact reserve t q (fun _ m => r (s m))

theorem sameSupport (o : Over I u) (p : Over I v) (s : u ⊆ v) (t : v ⊆ u) :
    Live H I u = Live H I v :=
  funext fun _ => propext ⟨fewer o t,fewer p s⟩

theorem rightCode (h : Bound I H B) (r : Strict H I)
    (a : Over I u) (b : Over I v) (l : 2 ≤ u.length) (g : 2 ≤ v.length)
    (e : code H I u = code H I v) (o : Over I w) :
    code H I (u++w) = code H I (v++w) := by
  have allow : ∀ E, Simple E → Simple E := fun _ x => x
  have t := (codeLaw allow h r a b l g).mpr e
  apply (codeLaw allow h r (overAppend a o) (overAppend b o)
    (by simp;omega) (by simp;omega)).mp
  intro E y s m z q
  rw [List.append_assoc,List.append_assoc]
  exact t E y s m (w++z) (overAppend (fun _ i => .inl (o _ i)) q)

#print axioms support
#print axioms sameSupport
#print axioms rightCode
end Residual
end Envelope
