import PoolLower
namespace Envelope
namespace Pool
open Copies Cells QueryDAG Transcript
variable {I : Nat → Prop} {E : Extension} {H G : Row}
variable {m a i j n x y : Nat} {w : Word}

def none : Extension := ⟨fun _ => False,fun _ => []⟩

theorem same (H : Row) : Path none H = H := by
  funext x i n
  apply propext
  refine ⟨fun t => ?_,Path.old⟩
  cases t with
  | old h => exact h
  | step h _ _ | self h => exact h.elim

theorem pureAsk (m a : Nat) (w : Word) : deep m a (none,w) = reply m a w := by
  funext j n
  apply propext
  change Valid m (none,w) ∧ Best (Path none (row m a)) w j n ↔ _
  rw [same]
  constructor
  · exact fun ⟨v,b⟩ => ⟨v.2.2.2,b⟩
  rintro ⟨l,b⟩
  exact ⟨⟨⟨⟨0,fun _ h => h.elim⟩,id,fun _ h => h.elim⟩,fun _ h => h.elim,
    fun x p => .inl (QueryDAG.visible b x p),l⟩,b⟩

def pureTree : Tree Word Scalar.Reply Word → Tree Q Scalar.Reply Word
  | .stop a => .stop a
  | .ask w f => .ask (none,w) (fun r => pureTree (f r))

theorem simulation (m a : Nat) (t : Tree Word Scalar.Reply Word) :
    readout (deep m a) (pureTree t) = readout (reply m a) t ∧
    (trace (deep m a) (pureTree t)).length = (trace (reply m a) t).length := by
  induction t with
  | stop => exact ⟨rfl,rfl⟩
  | ask w f ih =>
    simp only [pureTree,readout,trace,pureAsk,List.length_cons]
    exact ⟨(ih _).1,congrArg Nat.succ (ih _).2⟩

noncomputable def fixed (m : Nat) : Plan :=
  fun _ _ => pureTree (QueryDAG.run (QueryDAG.fixed m) m 0)

theorem upperBound (l : 0<m) :
    Accurate m (fixed m) ∧
    ∀ a, (trace (deep m a) (run (fixed m) m a)).length = m := by
  constructor
  · intro a h i
    rw [run,fixed,(simulation _ _ _).1]
    exact (QueryDAG.upperBound l).1 a h i
  intro a
  rw [run,fixed,(simulation _ _ _).2]
  exact (QueryDAG.upperBound l).2 a

theorem optimum (l : 0<m) (k : Nat) :
    (∃ f : Plan, Accurate m f ∧
      ∀ a ≤ m, (trace (deep m a) (run f m a)).length ≤ k) ↔ m ≤ k := by
  constructor
  · rintro ⟨f,h,y⟩
    exact Nat.le_trans (lowerBound l h) (y _ (Nat.zero_le _))
  exact fun h => ⟨_,(upperBound l).1,fun a _ => by rw [(upperBound l).2 a];exact h⟩

#print axioms optimum
end Pool
end Envelope
