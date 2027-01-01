import PriceBank
namespace Envelope
namespace Pricing
open Copies Cells SignedFace
variable {I : Nat → Prop} {H : Row} {w s u v : Word} {i j n : Nat}

abbrev Oracle := Word → Nat × Nat
variable {xs : List Seed} {e : Seed} {read : Oracle} {z : Int}

def CorrectOn (H : Row) (read : Oracle) (requests : List Word) :=
  ∀ w ∈ requests, Best H w (read w).1 (read w).2

def queries (xs : List Seed) (s u v : Word) :=
  (retained xs s).map (fun e => adjust e.input u v)

def price (read : Oracle) (u v : Word) (e : Seed) : Nat × Int :=
  let p := read (adjust e.input u v)
  (p.1,delta v e.score p.2)

def prices (read : Oracle) (xs : List Seed) (s u v : Word) :=
  (retained xs s).map (price read u v)

theorem costs (c : Book I H xs) (x : u ⊆ s) (y : v ⊆ s)
    (a : CorrectOn H read (queries xs s u v)) (m : e ∈ retained xs s) :
    let p := price read u v e
    Present I H s p.1 ∧ val H u v p.1 ≤ p.2 ∧ p.2 ≤ val H u v e.label ∧
      (val H u v e.label ≤ val H u v p.1 → e.label=p.1) := by
  obtain ⟨g,f⟩ := retainedLaw.mp m
  obtain ⟨⟨o,t,_⟩,b⟩ := c.correct e g
  have h := a _ (List.mem_map.mpr ⟨e,m,rfl⟩)
  refine ⟨?_,bracket b t.1 (x.trans f) (y.trans f) h⟩
  have l : Over I (adjust e.input u v) := fun _ z => o _ (stay (x.trans f) z)
  exact realized l ⟨ready t.1,_,h⟩ (f.trans (retain ..))

theorem feasible (c : Book I H xs) (x : u ⊆ s) (w : Word)
    (m : w ∈ queries xs s u v) :
    Over I w ∧ 2 ≤ w.length ∧ ∃ i n, Best H w i n := by
  obtain ⟨e,g,rfl⟩ := List.mem_map.mp m
  obtain ⟨f,b⟩ := retainedLaw.mp g
  obtain ⟨⟨o,p,_⟩,t⟩ := c.correct _ f
  have z : adjust e.input u v ⊆ e.input := stay (x.trans b)
  have y : Common H (adjust e.input u v) e.label := fun _ l => common t.1 _ (z l)
  exact ⟨fun _ l => o _ (z l),ready p.1,attain (realize y)⟩

def answer (read : Oracle) (xs : List Seed) (s u v : Word) :=
  let ps := prices read xs s u v
  ps.filter fun p => ps.all (fun t => decide (p.2 ≤ t.2))

theorem answerLaw :
    (j,z) ∈ answer read xs s u v ↔
    (∃ e ∈ retained xs s, price read u v e = (j,z)) ∧
    ∀ f ∈ retained xs s, z ≤ (price read u v f).2 := by
  simp [answer,prices,List.all_eq_true]

#print axioms costs
#print axioms feasible
end Pricing
end Envelope
