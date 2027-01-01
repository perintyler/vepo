import WinnerProblem
namespace Envelope
namespace Winners
open Counts Copies Residual
variable {xs ys u v w : Word} {x i j B : Nat} {I : Nat → Prop} {H : Row}
variable {T : Table} {ids targets : Word}

structure Listed (I : Nat → Prop) (H : Row) (ids targets : Word) : Prop where
  sources : ∀ x, x ∈ ids ↔ I x
  covers : ∀ w, Over I w → 2 ≤ w.length → listed H targets w

def choices (T : Table) (ids : Word) (i : Nat) :=
  ids.filter fun x => (T x i).isSome

def findWord (T : Table) (ids targets u : Word) (i : Nat) : Option Word :=
  let xs := choices T ids i
  (search xs (problem T targets u i)).map (expand xs)

theorem member (h : Valid H I T) (a : Listed I H ids targets) :
    x ∈ choices T ids i ↔ I x ∧ Reach H x i := by
  rw [choices,List.mem_filter,a.sources]
  exact ⟨fun ⟨o,p⟩ => ⟨o,(h.reached x o i).mp p⟩,fun ⟨o,p⟩ => ⟨o,(h.reached x o i).mpr p⟩⟩

theorem selected (h : Valid H I T) (a : Listed I H ids targets)
    (m : w ⊆ choices T ids i) : Over I w ∧ Common H w i :=
  ⟨fun _ y => ((member h a).mp (m y)).1,fun _ y => ((member h a).mp (m y)).2⟩

theorem correct (h : Valid H I T) (a : Listed I H ids targets)
    (e : findWord T ids targets u i = some w) :
    Over I w ∧ u ⊆ w ∧ Picks H w i := by
  obtain ⟨ys,t,rfl⟩ := Option.map_eq_some_iff.mp e
  obtain ⟨o,f⟩ := selected h a (sub (xs:=choices T ids i) (ys:=ys))
  exact ⟨o,(problemLaw h o f (a.covers _ o)).mp (found t).1⟩

theorem existsWord (h : Valid H I T) (a : Listed I H ids targets) (o : Over I u)
    (p : Live H I u i) : ∃ w, findWord T ids targets u i = some w := by
  obtain ⟨w,r,s,q⟩ := (support o).mp p
  have m : w ⊆ choices T ids i :=
    fun x y => (member h a).mpr ⟨r x y,((pick q.1).mp q).1 x y⟩
  obtain ⟨ys,e⟩ := encode m
  obtain ⟨b,f⟩ := selected h a (sub (xs:=choices T ids i) (ys:=ys))
  have t := (problemLaw (u:=u) h b f (a.covers _ b)).mpr
    ⟨fun _ n => e.mem_iff.mpr (s n),(MaxKey.permPick e).mpr q⟩
  unfold findWord
  cases g : search (choices T ids i) (problem T targets u i) with
  | none => exact False.elim (missing.mp g ys t)
  | some zs => exact ⟨expand (choices T ids i) zs,by simp [g]⟩

theorem wordLaw (h : Valid H I T) (a : Listed I H ids targets) (o : Over I u) :
    (findWord T ids targets u i).isSome = true ↔ Live H I u i := by
  rw [Option.isSome_iff_exists,support o]
  exact ⟨fun ⟨_,e⟩ => ⟨_,correct h a e⟩,fun t => existsWord h a o ((support o).mpr t)⟩

#print axioms correct
#print axioms wordLaw
end Winners
end Envelope
