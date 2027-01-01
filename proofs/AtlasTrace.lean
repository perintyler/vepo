import AtlasScan
namespace Atlas
variable {n : Nat}

open Trace
variable {X T V R O : Type}

def Local (key : X → T) (src : (T → Bool) → X → V) :=
  ∀ f g x, f (key x)=g (key x) → src f x=src g x

def Recovers (key : X → T) (src : (T → Bool) → X → V)
    (alg : Observer X V R O) (answer : O → X → Bool) :=
  ∀ f x, answer (output (src f) alg) x=f (key x)

theorem necessary {key : X → T} {src : (T → Bool) → X → V}
    {alg : Observer X V R O} {answer : O → X → Bool}
    (a : Local key src) (b : Recovers key src alg answer) (f : T → Bool) (x : X) :
    key x∈(reads (src f) alg).map key := by
  classical
  apply Classical.byContradiction
  intro no
  let g (t : T) := if t=key x then !(f t) else f t
  have e : log (src f) alg=log (src g) alg := by
    apply replay
    intro y h
    have u : key y≠key x := fun q => no (List.mem_map.mpr ⟨y,h,q⟩)
    exact a _ _ _ (by simp [g,u])
  have eq := (b f x).symm.trans ((congrArg (fun o => answer o x) (verdict e)).trans (b g x))
  simp [g] at eq

theorem lower {key : X → T} {src : (T → Bool) → X → V}
    {alg : Observer X V R O} {answer : O → X → Bool}
    (a : Local key src) (b : Recovers key src alg answer) (f : T → Bool)
    {ks : List T} (d : ks.Nodup) (l : ∀ t∈ks, ∃ x, key x=t) :
    ks.length≤(reads (src f) alg).length := by
  have h := d.length_le_of_subset (l₂:=(reads (src f) alg).map key) (by
    intro t m
    obtain ⟨x,rfl⟩ := l t m
    exact necessary a b f x)
  simpa using h

abbrev Machine (n : Nat) (R O : Type) := Observer (Fin n) Bool R O

open Classical in
noncomputable def receipt (m : Machine n R O) (x : Point n) : Reply n O :=
  (fun i => if cell x i (!(x i)) m then none else some (x i),output x m)

theorem traceExact (m : Machine n R O) :
    Exact (fun x => log x m) (receipt m) := by
  intro x y
  rw [product]
  apply forall_congr'
  intro i
  have h := product.mp (rfl : log x m=log x m) i
  by_cases e : y i=x i
  · simp [receipt,e,h]; exact Classical.em _
  · have q : y i= !(x i) := by cases a : x i <;> cases b : y i <;> grind
    by_cases v : cell x i (!(x i)) m
    · simp [receipt,q,v]
    · simp [receipt,v,q]

theorem traceScan (m : Machine n R O) :
    Complete (fun x => log x m) (reads (receipt m) (explore n O)) ∧
    ∀ x, ∃ v∈log (receipt m) (explore n O), Fits v.1 x ∧ v.2=output x m := by
  refine ⟨once (traceExact m),?_⟩
  intro x
  obtain ⟨⟨v,w,z⟩,h⟩ := lookup (traceExact m) (fun _ _ e => verdict e) x
  exact ⟨_,w,z,h _ w z⟩
#print axioms lower
#print axioms traceScan
end Atlas
