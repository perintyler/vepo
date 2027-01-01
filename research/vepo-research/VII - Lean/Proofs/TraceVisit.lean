import Agenda
namespace Siblings
variable {V E I A O X : Type}

open Trace
variable {B : Type}
def scan (decode : B → Offer X) : Nat → List (Task X) → Observer X B B Unit
  | 0,_ => .done ()
  | _+1,[] => .done ()
  | n+1,p::ps => .ask p.anchor id (fun b => scan decode n (expand p (decode b) ps))

variable {decode : B → Offer X} {src : X → B} {key : X → List Bool}

def Faithful (key : X → List Bool) (src : X → B) (decode : B → Offer X) :=
  ∀ x, Valid key x (decode (src x))

theorem book (src : X → B) (decode : B → Offer X) (k : Nat) (ps : List (Task X)) :
    log src (scan decode k ps)=(reads src (scan decode k ps)).map src := by
  induction k generalizing ps with
  | zero => rfl
  | succ k ih =>
    cases ps with
    | nil => rfl
    | cons p ps =>
      simp only [scan,log,reads,id_eq,List.map_cons,ih]

theorem count (h : Rigid key) (v : Faithful key src decode) {pool : List X}
    (b : Cover key pool) (z : X) (k : Nat) (ps : List (Task X))
    (a : Ready key ps) (n : need key pool ps≤k) :
    ((reads src (scan decode k ps)).map key).count (key z)=load key z ps := by
  induction k generalizing ps with
  | zero =>
    cases ps with
    | nil => rfl
    | cons p ps => have := decreases h (v p.anchor) a b; omega
  | succ k ih =>
    cases ps with
    | nil => rfl
    | cons p ps =>
      have e := decreases h (v p.anchor) a b
      have c := ih _ (prepared h (v p.anchor) a) (by omega)
      have t := release h (v p.anchor) (a p (by simp)) z ps
      simp only [scan,reads,id_eq,List.map_cons,List.count_cons,c,beq_iff_eq]
      unfold hit at t
      omega

def explore (decode : B → Offer X) (seed : X) (fuel : Nat) :=
  scan decode fuel [⟨seed,0⟩]

theorem once (h : Rigid key) (v : Faithful key src decode) {pool : List X}
    (b : Cover key pool) (seed : X) (fuel : Nat) (n : pool.length≤fuel) (z : X) :
    ((reads src (explore decode seed fuel)).map key).count (key z)=1 := by
  have u (xs : List X) : need key xs [⟨seed,0⟩]=xs.length := by
    induction xs with
    | nil => rfl
    | cons x xs ih =>
      simp [need,load] at ih ⊢
      omega
  unfold explore
  rw [count h v b z _ _ (by simp [Ready]) (by rwa [u])]
  simp [load]

theorem single {b : List Bool} {xs : List (List Bool)} (d : xs.Nodup) (m : b∈xs) :
    xs.count b=1 := by
  induction xs with
  | nil => contradiction
  | cons x xs ih =>
    rw [List.nodup_cons] at d
    by_cases e : x=b
    · subst x; simp [List.count_eq_zero.mpr d.1]
    · simp [e,ih d.2 (by simpa [Ne.symm e] using m)]

theorem exactCalls (h : Rigid key) (v : Faithful key src decode) {pool : List X}
    (b : Cover key pool) (seed : X) (fuel : Nat) (n : pool.length≤fuel)
    {keys : List (List Bool)} (d : keys.Nodup)
    (u : ∀ t, t∈keys ↔ ∃ x, key x=t) :
    (reads src (explore decode seed fuel)).length=keys.length := by
  have perm : ((reads src (explore decode seed fuel)).map key).Perm keys := by
    apply List.perm_iff_count.mpr
    intro t
    by_cases m : t∈keys
    · obtain ⟨x,rfl⟩ := (u _).mp m
      exact (once h v b seed fuel n x).trans (single d m).symm
    · have e : t∉(reads src (explore decode seed fuel)).map key := by
        intro r
        obtain ⟨x,_,l⟩ := List.mem_map.mp r
        exact m ((u _).mpr ⟨x,l⟩)
      rw [List.count_eq_zero.mpr e,List.count_eq_zero.mpr m]
  simpa using perm.length_eq
#print axioms once
#print axioms exactCalls
end Siblings
