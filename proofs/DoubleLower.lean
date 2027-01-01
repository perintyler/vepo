import DoubleObserver
namespace Envelope
namespace DoubleQuery
open QueryDAG Transcript Pool
variable {m a b i j k x y n : Nat} {w : Word} {q : Q} {E : Extension}

open Classical in
noncomputable def together (m : Nat) (q : Q) (r s : Scalar.Reply) : Result :=
  if Allowed m q then
    ((trim m q).2,(fun i => ∃ n, r i n),fun i => ∃ n, s i n)
  else ([],fun _ => False,fun _ => False)

theorem joinLaw (m a : Nat) (q : Q) :
    together m q (deep m a q) (deep m a (trim m q)) = observe m a q := by
  unfold together observe
  by_cases h : Allowed m q
  · rw [ite_eq_left h,ite_eq_left h,forget h,forget (legalTrim h)]
    simp only [trim,commonMax m 0 a]
  rw [ite_eq_right h,ite_eq_right h]

noncomputable def emulate (m : Nat) : Tree Q Result Word → Tree Q Scalar.Reply Word
  | .stop x => .stop x
  | .ask q next => .ask q (fun r =>
    .ask (trim m q) (fun s => emulate m (next (together m q r s))))

theorem simulate (m a : Nat) (u : Tree Q Result Word) :
    readout (deep m a) (emulate m u) = readout (observe m a) u ∧
    (trace (deep m a) (emulate m u)).length = 2*(trace (observe m a) u).length := by
  induction u with
  | stop => exact ⟨rfl,rfl⟩
  | ask q next ih =>
    simp only [emulate,trace,readout,joinLaw,List.length_cons]
    rw [(ih _).1,(ih _).2]
    exact ⟨rfl,by omega⟩

abbrev Strategy := List Pricing.Seed → (Q → Nat → Prop) → Tree Q Result Word
def run (f : Strategy) (m a : Nat) := f (book m) (Pool.free m (row m a))
def Accurate (m : Nat) (f : Strategy) :=
  ∀ a ≤ m, ∀ i, i ∈ readout (observe m a) (run f m a) ↔ Goal m a i

theorem lowerBound {f : Strategy} (l : 0<m) (h : Accurate m f) :
    m ≤ 2*(trace (observe m 0) (run f m 0)).length := by
  let g : Pool.Plan := fun xs u => emulate m (f xs u)
  have z : Pool.Accurate m g := by
    intro a t i
    change i ∈ readout (deep m a) (emulate m (run f m a)) ↔ _
    rw [(simulate _ _ _).1]
    exact h a t i
  exact Nat.le_trans (Pool.lowerBound l z) (Nat.le_of_eq (simulate m 0 (run f m 0)).2)

#print axioms lowerBound
end DoubleQuery
end Envelope
