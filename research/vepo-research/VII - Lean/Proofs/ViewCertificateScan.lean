import ViewCertificateSets
namespace Cache
namespace ViewCertificate
open ViewMerge ViewBundle ViewSplit ViewRefine Recode ViewCore ViewBatch ViewFirst ViewShared ViewInterval ViewLoop ViewIndex ViewReset SingletonTrace Residence Causal Preview Belief Obligation Holding BudgetOrder Compile BudgetCompare

variable {X E O U K : Type} {L : List (Event X E) → Prop} {P : Except E X → Prop}
  {g : Label X E O} {h : Label X E U} {f : X → K} {c : Cap K}
  {s t : O} {e : Event K E} {k : K} {r : Except E X}

variable {d : Nat} {q y : List (Event X E)} {x : Event X E}
  {g₀ : View K E → O} {A : List (Event X E) → Prop}
  {u : O → List K} {v : View K E}

variable {ts us : List (List (Event X E))}

variable {m n : Nat} {w : List (Event X E)}
  {G : Nat → View K E → O}

variable {J : Type} {fine : X → J} {cap : Cap J} {proj : J → K}
  {projector : View J E → View K E}

variable {T : X → Prop} {l : List X}

variable {i j a b : X}

variable {xs ys : List X} {ok : X → Bool}

variable [DecidableEq K] [DecidableEq J]

def scan (xs : List X) (ok : X → Bool) (f : X → K) (c : Cap K)
    (fine : X → J) (cap : Cap J) : Option (Failure X) :=
  let live := catalog xs ok f c fine
  match live.head? with
  | none => none
  | some a =>
    match mismatch xs f fine with
    | some (i,j) => some (.split a i j)
    | none =>
      match mismatch xs fine f with
      | some (i,j) =>
        if fitsKeys fine cap live then none else some (.merge i j live)
      | none =>
        match excess live f c fine cap with
        | some l => some (.load l)
        | none => none

def Verdict (xs : List X) (ok : X → Bool) (f : X → K) (c : Cap K)
    (fine : X → J) (cap : Cap J) : Option (Failure X) → Prop
  | none => Complete xs → ViewMerge.Rule (AllowedHit ok) f c fine cap
  | some b => Valid (AllowedHit ok) f c fine cap b

theorem correct :
    Verdict xs ok f c fine cap (scan xs ok f c fine cap) := by
  unfold scan
  dsimp only
  split
  · next u =>
    intro cov
    have z := vacant (cap:=cap) cov (List.head?_eq_none_iff.mp u)
    exact ⟨z.1,.inr (limited (ViewMerge.all z.2))⟩
  next a u =>
    split
    · next i j e =>
      have m := List.mem_of_mem_head? (show a∈(catalog xs ok f c fine).head? from u)
      exact ⟨active m,found e⟩
    next h =>
      split
      · next i j g =>
        split
        · next b =>
          intro cov
          exact ⟨fun _ => missing cov h,.inr (limited (ViewMerge.all (full cov (fitsIff.mp b))))⟩
        next b =>
          exact ⟨(found g).2,(found g).1,fun _ m => active m,fun z => b (fitsIff.mpr z)⟩
      next g =>
        split
        · next l r => exact failure r
        next r =>
          intro cov
          exact ⟨fun _ => missing cov h,.inl ⟨missing cov g,sets cov (missing cov g) r⟩⟩

theorem reject {b : Failure X} (p : scan xs ok f c fine cap=some b) :
    Valid (AllowedHit ok) f c fine cap b := by
  have v := correct (xs:=xs) (ok:=ok) (f:=f) (c:=c) (fine:=fine) (cap:=cap)
  rw [p] at v
  exact v

theorem law (cov : Complete xs) :
    scan xs ok f c fine cap=none ↔ ViewBundle.Any E (AllowedHit ok) f c fine cap := by
  constructor
  · intro h
    have v := correct (xs:=xs) (ok:=ok) (f:=f) (c:=c) (fine:=fine) (cap:=cap)
    rw [h] at v
    exact ViewMerge.law.2.1.mpr (v cov)
  intro p
  cases z : scan xs ok f c fine cap with
  | none => rfl
  | some b => exact (refutes (reject z) (zeroTest p)).elim

#print axioms correct
#print axioms reject
#print axioms law
end ViewCertificate
end Cache
