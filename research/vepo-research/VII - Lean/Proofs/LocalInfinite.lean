import LocalTotal
namespace Shared
namespace Schedule
namespace Repair
open Profiles.Linear Deficit
open scoped Classical
variable {X S : Type} {fs gs : List (Feature X)} {p q t : X → Prop} {x : X} {xs : List X} {k : Nat}

variable {F : List (Feature X) → Prop}

variable {bits : List (S → Bool)} {r s : X × S → Prop} {ts : List (X → Bool)} {groups : List (Group X S)}

namespace Local
variable {A B : X → List (Feature S)} {zs : List (X × S)}

theorem status (l : bits≠[]) :
    noLoss r bits ↔ meet r (fun _ => bits.map test) (fun _ => ones S::bits.map test) :=
  correlated l

theorem exactCost (l : bits≠[]) (d : xs.Nodup)
    (p : supported r (fun _ => bits.map test) xs) :
    affordable r s bits k ↔ noLoss (unionRows r s) bits ∧
      cost r (fun _ => bits.map test) xs+toll r (bits.map test)≤k := by
  simp only [affordable,status l]
  exact priceWithToll d p

theorem finiteLaw (l : bits≠[]) :
    (∃ k, affordable r s bits k) ↔ noLoss (unionRows r s) bits ∧
      ∃ xs : List X, xs.Nodup ∧ supported r (fun _ => bits.map test) xs := by
  constructor
  · rintro ⟨k,b⟩
    refine ⟨(globalPrice.mp b).1,?_⟩
    obtain ⟨zs,_,_,h⟩ := b
    exact finiteBad ((status l).mp h).1
  rintro ⟨v,xs,d,p⟩
  exact ⟨_,(exactCost l d p).mpr ⟨v,Nat.le_refl _⟩⟩

theorem bounded (l : bits≠[]) :
    (∃ k, ∀ groups : List (Group X S), groups.map Prod.fst=bits → valid groups →
      gap r (groups.flatMap outputs)≤k) ↔
      ∃ xs : List X, xs.Nodup ∧ supported r (fun _ => bits.map test) xs := by
  let u := fun _ : X × S => True
  have v : noLoss (unionRows r u) bits :=
    fun _ _ _ => (restrictLaw _ _).mpr (fun _ _ h z => h z (Or.inr trivial))
  have e := finiteLaw (r:=r) (s:=u) l
  simp only [globalPrice,v,true_and] at e
  exact e

#print axioms exactCost
#print axioms finiteLaw
#print axioms bounded
end Local
end Repair
end Schedule
end Shared
