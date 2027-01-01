import TargetOptimum
namespace Envelope
namespace PairOracle
open Transcript
variable {m a b i j k : Nat} {q : Pool.Q} {α β Q R S T : Type}

structure Adapter (Q R S T : Type) where
  question : Q → S
  recover : Q → T → R

def adapt (d : Adapter Q R S T) : Tree Q R α → Tree S T α
  | .stop x => .stop x
  | .ask q f => .ask (d.question q) (fun r => adapt d (f (d.recover q r)))

theorem run (d : Adapter Q R S T) (f : Q → R) (g : S → T)
    (h : ∀ q, d.recover q (g (d.question q)) = f q) (t : Tree Q R α) :
    readout g (adapt d t) = readout f t ∧
    trace g (adapt d t) = (trace f t).map d.question := by
  induction t with
  | stop => exact ⟨rfl,rfl⟩
  | ask q next ih =>
    simp only [adapt,readout,trace,h,List.map_cons]
    exact ⟨(ih _).1,congrArg (List.cons _) (ih _).2⟩

abbrev Pair := Nat × Nat
abbrev Bits := Bool × Bool
def bit (m a i : Nat) := decide (0<i ∧ i≤m ∧ a=i)
def oracle (m a : Nat) (p : Pair) : Bits := (bit m a p.1,bit m a p.2)

noncomputable def restore (m : Nat) (q : Pool.Q) (r : Bool) :=
  Target.deep m (if r then Target.tag m q else 0) q

theorem recovered (h : a≤m) (q : Pool.Q) :
    restore m q (bit m a (Target.tag m q)) = Target.deep m a q := by
  unfold restore bit
  split
  · rename_i e
    rw [decide_eq_true_eq] at e
    rw [e.2.2]
  rename_i e
  rw [decide_eq_true_eq] at e
  exact Classical.byContradiction fun z => by
    have := Target.hit z
    have f : a≠0 := by rintro rfl;exact z rfl
    omega

noncomputable def simpler (m : Nat) : Adapter Pool.Q Target.Result Pair Bits where
  question q := (Target.tag m q,Target.tag m (Target.trim m q))
  recover q r := Target.together m q (restore m q r.1) (restore m (Target.trim m q) r.2)

theorem reduce (h : a≤m) (q : Pool.Q) :
    (simpler m).recover q (oracle m a ((simpler m).question q)) = Target.observe m a q := by
  simp only [simpler,oracle,recovered h,Target.joinLaw]

#print axioms reduce
end PairOracle
end Envelope
