import BudgetSeparate
namespace Cache
namespace BudgetCompare
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.BudgetRange
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {A B D : Type} [DecidableEq K] [DecidableEq A] [DecidableEq B]
  {g : List (Arc A K E)} {h : List (Arc B K D)} {i : List A} {j : List B}
  {lo hi d : K → Nat} {m : Nat} {c : Cap K} {w v : List K}
open Cache.Compile

variable {ts : List (List (Event X E))} {a : Label X E A} {b : Label X E B}

def compareLabels (ts : List (List (Event X E))) (f : X → K)
    (a : Label X E A) (b : Label X E B) (m : Nat) (lo hi : K → Nat) :=
  compareAll (graph ts a f) (initial ts a) (graph ts b f) (initial ts b) m lo hi

theorem interval (q : ∀ k, lo k≤hi k) :
    compareLabels ts f a b m lo hi=true ↔
      ∀ c, Admits m lo hi c → Compile.test ts a f c=true → Compile.test ts b f c=true := by
  rw [compareLabels,BudgetCompare.law q]
  simp only [Implication,Can,Compile.test,Holding.law]

theorem full {p : Nat} (q : m < p*2) :
    compareLabels ts f a b m (fun _ => 0) (fun _ => p)=true ↔ Preserves (corpus ts) f a b := by
  rw [compareLabels,BudgetCompare.law (fun _ => Nat.zero_le _),
    Compile.edges,Compile.edges,Compile.starts,Compile.starts,sameCorpus q]
  simp only [Implication,Admits,Inside,Nat.zero_le,true_and,Bounded,Can,and_imp]

theorem binary :
    compareLabels ts f a b 1 (fun _ => 0) (fun _ => 1)=true ↔ Preserves (corpus ts) f a b :=
  full (by decide)

#print axioms interval
#print axioms full
#print axioms binary
end BudgetCompare
end Cache
