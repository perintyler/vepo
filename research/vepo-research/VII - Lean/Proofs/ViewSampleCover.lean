import ViewCertificateScan
namespace Cache
namespace ViewSample
open ViewCertificate ViewMerge ViewBundle ViewSplit ViewRefine Recode ViewCore ViewBatch ViewFirst ViewShared ViewInterval ViewLoop ViewIndex ViewReset SingletonTrace Residence Causal Preview Belief Obligation Holding BudgetOrder Compile BudgetCompare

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

def Reaches (xs : List X) (ok : X → Bool) (f : X → K) :=
  ∀ a, ok a=true → ∃ b∈xs, ok b=true ∧ f b=f a

def Constant (ok : X → Bool) (fine : X → J) :=
  ∀ a b, ok a=true → ok b=true → fine a=fine b

variable [DecidableEq K] [DecidableEq J]

def Uniform (E : Type) (xs : List X) (ok : X → Bool) (f : X → K) (fine : X → J) :=
  ∀ c cap, scan xs ok f c fine cap=none ↔ ViewBundle.Any E (AllowedHit ok) f c fine cap

def Adequate (xs : List X) (ok : X → Bool) (f : X → K) (fine : X → J) :=
  Reaches xs ok f ∧ ((∃ a, ok a=true) → mismatch xs f fine=none →
    Coarsens f fine ∧ (mismatch xs fine f=none → Coarsens fine f ∨ Constant ok fine))

omit [DecidableEq K] in
theorem localCover (m : a∈xs) (t : Active (AllowedHit ok) f c a) :
    fine a ∈ (catalog xs ok f c fine).map fine := by
  apply represented
  exact List.mem_filter.mpr ⟨m,by simpa [Active,AllowedHit,fitsTest,Fits] using t⟩

omit [DecidableEq K] in
theorem present (cov : Reaches xs ok f) (m : Active (AllowedHit ok) f c a) :
    ∃ b, f b=f a ∧ fine b∈(catalog xs ok f c fine).map fine := by
  obtain ⟨b,t,k,r⟩ := cov a m.1
  exact ⟨b,r,localCover t ⟨k,r.symm ▸ m.2⟩⟩

omit [DecidableEq K] in
theorem representedLive (cov : Reaches xs ok f) (ns : Coarsens f fine)
    (m : Active (AllowedHit ok) f c a) : fine a∈(catalog xs ok f c fine).map fine := by
  obtain ⟨b,r,h⟩ := present (fine:=fine) cov m
  exact ns b a r ▸ h

omit [DecidableEq K] in
theorem enough (cov : Reaches xs ok f) (ns : Coarsens f fine)
    (v : Fits cap (pack fine (catalog xs ok f c fine))) :
    Together (AllowedHit ok) f c fine cap := by
  refine ⟨_,v,?_⟩
  rintro _ ⟨a,t,b,rfl⟩
  exact Cache.mem.mpr (List.mem_map.mp (representedLive (a:=a) (c:=c) cov ns ⟨t,b⟩))

theorem coincidence (s : scan xs ok f c fine cap=none)
    (m : a∈catalog xs ok f c fine) : mismatch xs f fine=none := by
  unfold scan at s
  dsimp only at s
  split at s
  · next h => rw [List.head?_eq_none_iff.mp h] at m; cases m
  split at s
  · cases s
  assumption

theorem sound (h : ViewBundle.Any E (AllowedHit ok) f c fine cap) :
    scan xs ok f c fine cap=none := by
  cases z : scan xs ok f c fine cap with
  | none => rfl
  | some b => exact (refutes (reject z) (zeroTest h)).elim

#print axioms localCover
#print axioms present
#print axioms representedLive
#print axioms enough
#print axioms coincidence
#print axioms sound
end ViewSample
end Cache
