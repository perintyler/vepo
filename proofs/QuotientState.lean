import JumpBuilder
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

def Mode (bD : Bool) (E : Graph) := bD=true → DAG E

abbrev State (ids : Word) (B : Nat) (bD : Bool) (T : Winners.Table) (E : Graph) :=
  Eligible ids B T (Mode bD) E

theorem transferMode {P Q : Graph → Prop} (h : ∀ G, P G → Q G)
    (t : Toggles I B P E F) : Toggles I B Q E F := by
  induction t with
  | stay a p => exact .stay a (h _ p)
  | move a b p q l u v s => exact .move a b (h _ p) (h _ q) l u v s
  | join _ _ p q => exact .join p q
  | back _ p => exact .back p

theorem within (a : State ids B bD T E) (b : State ids B bD T F) :
    Toggles (visible ids) B (Mode bD) E F := by
  obtain ⟨_,p,_⟩ := shortest a.1 b.1
  exact transferMode (fun _ h e => h (a.2 e) (b.2 e)) (toggles p)

theorem hasTable (a : Box (visible ids) E B) : ∃ T, Real ids B T E := by
  classical
  let f (i : Nat) := (List.range B).filter fun j => decide (E i j)
  have e : Planner.arcs f=E := by
    funext i j
    apply propext
    simp [Planner.arcs,f]
    exact fun h => (a.2 _ _ h).2
  exact ⟨Planner.table B f,a,by rw [← e];exact Planner.realizes (by rw [e];exact a)⟩

theorem observer (a : Real ids B T E) (b : Real ids B U F) :
    Edits.Same ids (List.range B) T U ↔
    Substitutable (visible ids) (Rewire.row (visible ids) E) (Rewire.row (visible ids) F) := by
  have m := necessary a.1.1 a.2
  have l := necessary b.1.1 b.2
  have t : Bound (visible ids) (input ids B T) B :=
    ⟨m.inside,fun _ _ _ v => ⟨(dataLaw.mp v).1,(dataLaw.mp v).2.1⟩⟩
  have u : Bound (visible ids) (input ids B U) B :=
    ⟨l.inside,fun _ _ _ v => ⟨(dataLaw.mp v).1,(dataLaw.mp v).2.1⟩⟩
  have h := (full t (cut a.1) (unitsInput m) (units _ _)).mp (tableSame a)
  have g := (full u (cut b.1) (unitsInput l) (units _ _)).mp (tableSame b)
  unfold Edits.Same
  rw [full t u (unitsInput m) (unitsInput l),full (cut a.1) (cut b.1) (units _ _) (units _ _)]
  constructor
  · intro s w o z j k
    exact (h w o z j k).symm.trans ((s w o z j k).trans (g w o z j k))
  intro s w o z j k
  exact (h w o z j k).trans ((s w o z j k).trans (g w o z j k).symm)

#print axioms within
#print axioms observer
end Jump
end Fixed
end Geometry
end Rewire
end Envelope
