import TagView
namespace EndTrim
open scoped Classical
variable {X : Type} {R : X → Nat → Nat → Prop} {x : X} {i j a b : Nat}

variable {d h k n : Nat} {ms ns : List Bool} {w u v : Word}

namespace Tags

variable {p q r f s t : Nat} {l m : Word}

noncomputable def volume (ls ms : List Word) (F : Word → Word → Prop) :=
  (ms.map fun m => hits ls fun l => F l m).sum

theorem productRule (ls ms : List Word) (L H G U V : Word → Prop)
    (F : Word → Word → Prop) (z : ∀ l, G l ↔ L l ∨ H l)
    (y : ∀ l m, F l m ↔ U m ∧ L l ∨ V m ∧ H l) :
    volume ls ms F=
      hits ms (fun w => U w ∧ V w)*hits ls G +
      (hits ms U-hits ms (fun w => U w ∧ V w))*hits ls L +
      (hits ms V-hits ms (fun w => U w ∧ V w))*hits ls H := by
  unfold volume
  induction ms with
  | nil => simp [hits]
  | cons w ms ih =>
    rw [List.map_cons,List.sum_cons,ih,step w ms,step w ms,step w ms]
    by_cases u : U w
    · by_cases v : V w
      · have e : (fun l => F l w)=G := by funext l; simp [y,z,u,v]
        rw [e];simp only [u,v, and_self,ite_true];grind
      have e : (fun l => F l w)=L := by funext l; simp [y,u,v]
      rw [e];simp only [u,v,and_false,ite_true,ite_false];grind
    by_cases v : V w
    · have e : (fun l => F l w)=H := by funext l; simp [y,u,v]
      rw [e];simp only [u,v,false_and,ite_true,ite_false];grind
    have e : hits ls (fun l => F l w)=0 := noHits.mpr fun l _ => by simp [y,u,v]
    rw [e];simp [u,v]

#print axioms productRule
end Tags
end EndTrim
