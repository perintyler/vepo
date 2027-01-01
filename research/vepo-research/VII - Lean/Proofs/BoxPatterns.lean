import BoxAgreement
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}

namespace Geometry
open Duel.Data
variable {ids : Word} {T U : Winners.Table}
namespace Fixed
variable {k : Nat}
variable {z : Nat}

namespace Jump
variable {bD : Bool} {V : Winners.Table}
variable {A C : Winners.Table}

def patterns (ids : Word) (B : Nat) (T : Winners.Table) : Word → List Winners.Table
  | [] => [T]
  | j::xs =>
    if j∈ids then patterns ids B T xs else
      (patterns ids B T xs).flatMap fun V =>
        (SearchWidth.profiles (B-2) ids.eraseDups).map fun f i y =>
          if y=j then (f i).map Nat.succ else V i y

theorem patternsLaw (a : Real ids B T E) (b : Real ids B U F)
    (s : Edits.Same ids (List.range B) T U) (xs : Word) (l : ∀ j∈xs, j<B) :
    ∃ V∈patterns ids B T xs, Edits.Agree ids xs U V := by
  have m := necessary a.1.1 a.2
  have g := necessary b.1.1 b.2
  have v := Width.fixedVisible m g s
  induction xs with
  | nil => exact ⟨T,List.mem_singleton_self _,by simp [Edits.Agree,Edits.InBox]⟩
  | cons j xs ih =>
    obtain ⟨V,t,e⟩ := ih (fun _ p => l _ (List.mem_cons_of_mem _ p))
    have z := l j (by simp)
    rw [patterns]
    split
    · rename_i h
      have eq (ys : Word) (Y) (w : Y∈patterns ids B T ys) : ∀ i, Y i j=T i j := by
        clear t e l
        induction ys generalizing Y with
        | nil => obtain rfl := List.mem_singleton.mp w;exact fun _ => rfl
        | cons y ys ih =>
          rw [patterns] at w
          split at w
          · exact ih _ w
          rename_i n
          obtain ⟨X,a,b⟩ := List.mem_flatMap.mp w
          obtain ⟨_,_,rfl⟩ := List.mem_map.mp b
          have ne : j≠y := fun p => n (p ▸ h)
          intro i
          simp [ne,ih X a i]
      refine ⟨_,t,?_⟩
      rintro ⟨i,k⟩ ⟨p,q⟩
      rcases List.mem_cons.mp q with rfl|r
      · exact (v _ p _ h).symm.trans (eq xs _ t i).symm
      exact e (i,k) ⟨p,r⟩
    rename_i h
    let f (i : Nat) := (U i j).map Nat.pred
    have small (i) (p : i∈ids.eraseDups) (n) (w : f i=some n) : n≤B-2 := by
      have u := List.mem_eraseDups.mp p
      obtain ⟨d,o,rfl⟩ := Option.map_eq_some_iff.mp w
      have := short b.1 (b.1.1 i u) ((b.2 _ u _ z d).mp o)
      cases d <;> simp <;> omega
    obtain ⟨r,w,k⟩ := SearchWidth.enumerate small
    refine ⟨_,List.mem_flatMap.mpr ⟨V,t,List.mem_map.mpr ⟨r,w,rfl⟩⟩,?_⟩
    rintro ⟨i,y⟩ ⟨p,q⟩
    by_cases c : y=j
    · subst y
      have u := k i (List.mem_eraseDups.mpr p)
      simp only [Edits.get,ite_true,eq_self,u,f]
      cases d : U i j with
      | none => rfl
      | some n =>
        cases n with
        | zero => exact False.elim (h ((g.zero _ p _ z d) ▸ p))
        | succ n => rfl
    have d : U i y=V i y := e (i,y) ⟨p,(List.mem_cons.mp q).resolve_left c⟩
    simp [Edits.get,c,d]

#print axioms patternsLaw
end Jump
end Fixed
end Geometry
end Rewire
end Envelope
