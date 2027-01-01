import StopRate
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

namespace Stop
open scoped Classical
variable {P : List X → Option Y} {ok a c : Y → Prop} {l : List X}

variable {seeds : List Z} {π : Plan X Y Z} {d r : Int}

open Transition Mean.Ratio BinaryMenu
variable {j m k' : Nat}

def expectedPair (xs ys : List Word) (T b : Nat) :=
  menuSide T xs ys ∧
  ∀ (Z : Type) (seeds : List Z) (sample : Estimator Word Z) (r d : Int),
    0<seeds.length → success xs b seeds sample → success ys b seeds sample →
    0≤r → 0<d → (budget xs seeds sample r d ∨ budget ys seeds sample r d) →
    (level T b:Int)*d≤240*r

theorem mappedLower (t : 64≤T) (v : Transition.late T b) (h : Design T b m j k')
    {f : Nat → Word} (p : Embeds f) :
    expectedPair ((world m j k' low).map f) ((world m j k' high).map f) T b := by
  have a := Transition.identity h.common h.mass
  refine ⟨mapped p a,?_⟩
  intro Z seeds sample r d l u y b0 w e
  have m0 := a.1
  have g := Transition.conflict t v h
  rw [worldLaw] at m0
  rw [worldLaw,worldLaw] at g
  rw [worldLaw,List.map_append] at u
  rw [worldLaw,List.map_append] at y
  rw [worldLaw,worldLaw,List.map_append,List.map_append] at e
  have apartMap (us : List Nat) : ∀ x∈(emit 0 (shared m j)).map f,
      x∉(tail m j k' us).map f := by
    intro x l n
    obtain ⟨a,z,rfl⟩ := List.mem_map.mp l
    obtain ⟨q,s,r⟩ := List.mem_map.mp n
    exact apart m j k' us a z ((p _ _).mp r ▸ s)
  have len := rareSize (us:=low) m j k' (Or.inl rfl)
  have len' := rareSize (us:=high) m j k' (Or.inr rfl)
  have z := stoppedPair (b:=b) (apartMap low) (apartMap high)
    (by rw [List.length_map,List.length_map,len,len'])
    (by rw [← List.map_append,List.length_map,m0];omega)
    (by rw [← List.map_append,← List.map_append,Rare.mapGain p,Rare.mapGain p];exact g)
    l u y w e
  rw [← List.map_append,List.length_map,m0,List.length_map,len] at z
  exact expectedRate t h w b0 z

theorem sequential (t : 64≤T) (w : Transition.late T b) :
    ∃ d, 0<d ∧ ∃ ws zs : List Word, ws.length=T ∧ zs.length=T ∧ Long ws d ∧ Long zs d ∧
      expectedPair (BinaryMenu.run ws (T+d)) (BinaryMenu.run zs (T+d)) T b := by
  obtain ⟨_,_,_,h⟩ := existsDesign t w
  obtain ⟨d,l,ws,zs,a,e,p,q,_,u,r,s⟩ := representationPair (Transition.identity h.common h.mass)
  exact ⟨_,l,_,_,a,e,p,q,by rw [r,s];exact mappedLower t w h u⟩

#print axioms sequential
end Stop
end Marginal
end Occupancy
