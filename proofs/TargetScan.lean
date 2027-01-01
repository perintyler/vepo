import TargetLower
namespace Envelope
namespace Target
open QueryDAG Transcript Pool
variable {m a b i j k x y n : Nat} {w : Word} {q : Q} {E : Extension} {α : Type}

def test (m i j : Nat) := DoubleQuery.trial m (min i j) (max i j)

open Classical in
noncomputable def select (m i j : Nat) (r : Result) (d : Nat) :=
  if ¬r.2.1 (sink m (max i j)) then max i j
  else if ¬r.2.2 (sink m (min i j)) then min i j else d

theorem identify (u : Scalar.privateID m i) (v : Scalar.privateID m j) (a d : Nat) :
    select m i j (observe m a (test m i j)) d = if a=i ∨ a=j then a else d := by
  have p : DoubleQuery.Pair m (min i j) (max i j) := by
    unfold DoubleQuery.Pair
    unfold Scalar.privateID at *
    omega
  have z := DoubleQuery.good p
  have t : DoubleQuery.Allowed m (test m i j) := ⟨z.1,z.2.1,z.2.2.1⟩
  rw [narrow t]
  obtain ⟨_,b,c⟩ := DoubleQuery.answers p a
  unfold select test
  simp only [b,c]
  grind

noncomputable def scan (m : Nat) (F : Nat → α) : Word → Nat → Tree Q Result α
  | [],d => .stop (F d)
  | [i],d => .ask (test m i i) (fun r => .stop (F (select m i i r d)))
  | i::j::xs,d => .ask (test m i j) (fun r => scan m F xs (select m i j r d))

theorem validScan (F : Nat → α) (a d : Nat)
    (h : ∀ x ∈ w, Scalar.privateID m x) :
    readout (observe m a) (scan m F w d) = F (if a ∈ w then a else d) ∧
    (trace (observe m a) (scan m F w d)).length = (w.length+1)/2 := by
  induction w,d using scan.induct m with
  | case1 d => simp [scan,readout,trace]
  | case2 i d =>
    have b := h i (by simp)
    simp [scan,readout,trace,identify b b]
  | case3 i j xs d ih =>
    have b := h i (by simp)
    have c := h j (by simp)
    obtain ⟨r,s⟩ := ih (observe m a (test m i j)) (by grind)
    rw [scan,readout,trace,List.length_cons,r,s,identify b c]
    simp only [List.mem_cons,List.length_cons]
    constructor
    · grind
    omega

#print axioms identify
#print axioms validScan
end Target
end Envelope
