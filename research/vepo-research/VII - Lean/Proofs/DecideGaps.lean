import DecideEdges
namespace Envelope
namespace Winners
open Counts Copies Residual
variable {xs ys u v w : Word} {x i j B : Nat} {I : Nat → Prop} {H : Row}
variable {T : Table} {ids targets : Word}

open Competition

def total (T : Table) (w : Word) (i : Nat) := (w.map fun x => (T x i).getD 0).sum

def gap (T : Table) (u v : Word) (i j : Nat) :=
  total T u i + total T v j == total T v i + total T u j

def relevant (fork : Bool) (T : Table) (ids targets u v : Word) (i j : Nat) :=
  if fork then can T ids targets u i && can T ids targets u j
  else edge T ids targets u i j || edge T ids targets v i j

def agree (fork : Bool) (T : Table) (ids targets u v : Word) :=
  (targets.all fun i => can T ids targets u i == can T ids targets v i) &&
  targets.all fun i => targets.all fun j =>
    gap T u v i j || !(relevant fork T ids targets u v i j)

def Needed (fork : Bool) (H : Row) (I : Nat → Prop) (u v : Word) (i j : Nat) :=
  if fork then Live H I u i ∧ Live H I u j
  else Edge H I u i j ∨ Edge H I v i j

variable {fork : Bool}

theorem relevance (h : Valid H I T) (a : Listed I H ids targets)
    (o : Over I u) (r : Over I v) :
    relevant fork T ids targets u v i j = true ↔ Needed fork H I u v i j := by
  cases fork <;> simp [Needed,relevant,canLaw h a o,edgeLaw h a o,edgeLaw h a r]

theorem onList (a : Listed I H ids targets) (o : Over I u) (p : Live H I u i) :
    i ∈ targets := by
  obtain ⟨w,t,q⟩ := p
  exact a.covers _ (overAppend o t) q.1 i ((pick q.1).mp q).1

theorem totalLaw (h : Valid H I T) (o : Over I u) (p : Live H I u i) :
    total T u i = cost H u i :=
  congrArg List.sum (List.map_congr_left fun x m => h.costed x (o x m) i (feasible p x m))

theorem members (b : ∀ y, Live H I u y ↔ Live H I v y)
    (e : Needed fork H I u v i j) : Live H I u i ∧ Live H I u j := by
  unfold Needed at e
  split at e
  · exact e
  rcases e with t|t
  · exact ⟨reaches t,reaches (And.intro t.2 t.1)⟩
  exact ⟨(b i).mpr (reaches t),(b j).mpr (reaches (And.intro t.2 t.1))⟩

theorem gapLaw (h : Valid H I T) (o : Over I u) (r : Over I v)
    (b : ∀ y, Live H I u y ↔ Live H I v y)
    (e : Needed fork H I u v i j) : gap T u v i j = true ↔ EqualAt H u v i j := by
  obtain ⟨p,q⟩ := members b e
  rw [gap,beq_iff_eq,totalLaw h o p,totalLaw h o q,
    totalLaw h r ((b i).mp p),totalLaw h r ((b j).mp q)]
  rfl

#print axioms gapLaw
end Winners
end Envelope
