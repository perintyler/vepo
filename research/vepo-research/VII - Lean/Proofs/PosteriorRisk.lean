import RefinedDiagonal
namespace Occupancy
namespace Posterior
open Hall Hall.Seed Hall.Seed.Anonymous Batch Marginal Marginal.Stop Marginal.Stop.Many
open scoped Classical
variable {I X Y Z K : Type} {is js : List I} {obs : I → List X} {key : X → K}
variable {accept : I → Y → Prop} {choices : List Y} {n : Nat} {f g : Int}

def factors (is : List I) (obs : I → List X) (key : X → K) :=
  ∃ (d : Int) (atoms : List X) (w : I → K → Int), 0<d ∧
    ∀ i∈is, ∀ F : X → Int,
      d*add (obs i) F=add atoms (fun x => w i (key x)*F x)

theorem minimize (s : List X) (u : X → Int) (base : X) :
    ∃ x, ∀ y∈s, u x≤u y := by
  cases e : (s.map u).min? with
  | none =>
    have a := List.min?_eq_none_iff.mp e
    exact ⟨base,by simp [List.map_eq_nil_iff.mp a]⟩
  | some j =>
    obtain ⟨m,p⟩ := List.min?_eq_some_iff.mp e
    obtain ⟨x,_,rfl⟩ := List.mem_map.mp m
    exact ⟨x,fun _ h => p _ (List.mem_map_of_mem h)⟩

def risk (obs : I → List X) (js : List I) (loss : I → Y → Int) (t : X → Y) :=
  add js (fun i => add (obs i) (fun x => loss i (t x)))

theorem reduce (p : factors is obs key) (m : js⊆is) (loss : I → Y → Int)
    (base : Y) (t : X → Y) :
    ∃ u : K → Y, risk obs js loss (u ∘ key)≤risk obs js loss t := by
  obtain ⟨d,atoms,w,q,h⟩ := p
  let L := fun k y => add js (fun i => w i k*loss i y)
  have e (a : X → Y) : d*risk obs js loss a=add atoms (fun x => L (key x) (a x)) := by
    rw [risk,← Mean.multiply]
    unfold L
    rw [exchange (xs:=atoms)]
    exact addExt (fun _ r => h _ (m r) _)
  have b (k : K) := minimize (atoms.map t) (L k) base
  let u := fun k => (b k).choose
  refine ⟨u,Int.le_of_mul_le_mul_left ?_ q⟩
  rw [e,e]
  exact weaker (fun x r => (b (key x)).choose_spec _ (List.mem_map_of_mem r))

#print axioms reduce
end Posterior
end Occupancy
