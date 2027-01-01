import ViewCertificateBad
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

variable [DecidableEq J]

def reps (fine : X → J) : List X → List X
  | [] => []
  | x::l =>
    let p := reps fine l
    if fine x∈p.map fine then p else x::p

theorem included (fine : X → J) (l : List X) : reps fine l ⊆ l := by
  induction l with
  | nil => simp [reps]
  | cons x l h =>
    simp only [reps]
    split
    · exact fun _ m => .tail _ (h m)
    exact List.cons_subset_cons _ h

theorem uniqueKeys (fine : X → J) (l : List X) : ((reps fine l).map fine).Nodup := by
  induction l with
  | nil => simp [reps]
  | cons x l h =>
    simp only [reps]
    split
    · exact h
    exact List.nodup_cons.mpr ⟨by assumption,h⟩

theorem represented (m : a∈l) : fine a ∈ (reps fine l).map fine := by
  induction l with
  | nil => cases m
  | cons x l ih =>
    simp only [reps]
    split
    · next p =>
      rcases List.mem_cons.mp m with rfl|t
      · exact p
      exact ih t
    rcases List.mem_cons.mp m with rfl|t
    · exact List.mem_cons_self ..
    exact .tail _ (ih t)

def catalog (xs : List X) (ok : X → Bool) (f : X → K) (c : Cap K) (fine : X → J) :=
  reps fine (xs.filter fun x => ok x && fitsTest c [f x])

def AllowedHit (ok : X → Bool) (x : X) := ok x=true

theorem active (m : a∈catalog xs ok f c fine) : Active (AllowedHit ok) f c a := by
  have p := (List.mem_filter.mp (included _ _ m)).2
  simpa [Active,AllowedHit,fitsTest,Fits] using p

theorem covers (cov : Complete xs) (m : Active (AllowedHit ok) f c a) :
    fine a∈(catalog xs ok f c fine).map fine := by
  apply represented
  exact List.mem_filter.mpr ⟨cov a,by simpa [Active,AllowedHit,fitsTest,Fits] using m⟩

theorem full (cov : Complete xs) (h : Fits cap (pack fine (catalog xs ok f c fine))) :
    Together (AllowedHit ok) f c fine cap := by
  refine ⟨_,h,?_⟩
  rintro _ ⟨x,b,d,rfl⟩
  exact Cache.mem.mpr (List.mem_map.mp (covers (fine:=fine) (ok:=ok) (f:=f) (c:=c)
    (a:=x) cov ⟨b,d⟩))

theorem vacant (cov : Complete xs) (h : catalog xs ok f c fine=[]) :
    NoSplit (AllowedHit ok) f c fine ∧ Together (AllowedHit ok) f c fine cap := by
  refine ⟨?_,full cov (by simp [h,pack,Fits])⟩
  rintro ⟨x,m⟩
  have v := covers (fine:=fine) (a:=x) (f:=f) (ok:=ok) (c:=c) cov m
  rw [h] at v
  cases v

#print axioms included
#print axioms uniqueKeys
#print axioms represented
#print axioms active
#print axioms covers
#print axioms full
#print axioms vacant
end ViewCertificate
end Cache
