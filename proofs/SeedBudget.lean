import SeedVolume
namespace Occupancy
namespace Hall
open Batch Marginal
open scoped Classical
variable {I X : Type} {is : List I} {xs : List X} {i : I} {x : X}
variable {need : I → Int} {R : I → X → Prop} {s t : I → Prop}

namespace Seed
variable {Z Y : Type} {obs : I → List X} {accept : I → Y → Prop} {a g n : Nat}
variable {seeds : List Z} {est : X → Z → Y}

noncomputable def hit (obs : I → List X) (accept : I → Y → Prop) (s : I → Prop)
    (est : X → Z → Y) (i : I) (x : X) (z : Z) :=
  bit (s i ∧ known obs i x ∧ accept i (est x z))

theorem hitting (m : i∈is) (d : (obs i).Nodup) (s : I → Prop)
    (accept : I → Y → Prop) (seeds : List Z) (est : X → Z → Y) :
    (if s i then wins obs accept seeds est i else 0)=
      add (keys is obs) (fun x => add seeds (fun z => hit obs accept s est i x z)) := by
  by_cases e : s i
  · rw [ite_eq_left e,wins,restrict d m]
    apply addExt
    intro x _
    by_cases r : x∈obs i
    · simp [hit,known,e,r]
    simp [hit,known,e,r,bit,constant]
  simp [e,hit,bit,constant]

theorem budget (d : is.Nodup) (p : ∀ i∈is, (obs i).Nodup)
    (h : apart is accept) (s : I → Prop) (seeds : List Z) (est : X → Z → Y) :
    mass is s (wins obs accept seeds est)≤
      seeds.length*supply is (known obs) s (keys is obs) := by
  rw [mass,addExt (g:=fun i => add (keys is obs)
    (fun x => add seeds (fun z => hit obs accept s est i x z)))
    (fun i m => hitting m (p i m) s accept seeds est),exchange,supply,← Mean.multiply]
  apply weaker
  intro x _
  rw [exchange,← constant]
  apply weaker
  intro z _
  apply Hall.unit d
  · exact fun i m j l a b => h i m j l _ a.2.2 b.2.2
  exact fun i m a => ⟨i,m,a.1,a.2.1⟩

#print axioms budget
end Seed
end Hall
end Occupancy
