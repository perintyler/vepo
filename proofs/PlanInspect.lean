import PlanOptimal
namespace Envelope
namespace ForkPlan
open RankedFork OrderedDepth AuditWalk Leaves
variable {ids xs : Word} {a b i j x y c n m B d k e T : Nat}

open Transcript EmitGraph
variable {t : PlanTree} {q : Ask} {p : Packet}

abbrev Log := List (Packet × Option Bool)

def simulate (f : Packet → Bool) : PlanTree → List Bool → Nat × Log
  | .stop x,_ => (x,[])
  | .ask p next,mask =>
    let z := if mask.headD false then none else some (f p)
    let (label,log) := simulate f (next z) mask.tail
    (label,(p,z)::log)

def Spaced (T : Nat) : Log → Prop
  | [] => True
  | (p,_)::log =>
    (p.rows.map Prod.fst).Nodup ∧ p.rows.length≤7 ∧
    (∀ x∈p.rows.map Prod.fst, T≤x ∧ x<T+7) ∧ Spaced (T+7) log

variable {f : Packet → Bool} {mask : List Bool}

theorem spaced (s : Safe ids B T t) : Spaced T (simulate f t mask).2 := by
  induction t generalizing T mask with
  | stop => trivial
  | ask p next ih =>
    obtain ⟨⟨r,v,rfl⟩,g⟩ := s
    have a := rows (T:=T) v
    rw [simulate]
    simp only [Spaced]
    exact ⟨a.1,a.2.1,a.2.2,ih _ (g _)⟩

theorem robust (z : Retry.Robust f i t e k) (r : mask.count true≤e) :
    (simulate f t mask).1=i ∧ (simulate f t mask).2.length≤k := by
  induction t generalizing mask e k with
  | stop x => exact ⟨z,Nat.zero_le _⟩
  | ask p next ih =>
    cases k with
    | zero => exact False.elim z
    | succ k =>
      have aux : ∀ v, (simulate f (next v) mask.tail).1=i ∧
          (simulate f (next v) mask.tail).2.length≤k →
          (simulate f (next v) mask.tail).1=i ∧
          ((p,v)::(simulate f (next v) mask.tail).2).length≤k+1 :=
        fun v a => ⟨a.1,Nat.succ_le_succ a.2⟩
      rw [simulate]
      apply aux
      cases mask with
      | nil => exact ih _ z.1 (mask:=[]) (Nat.zero_le _)
      | cons b bs =>
        cases b with
        | false => exact ih _ z.1 (mask:=bs) (by simpa using r)
        | true =>
          simp at r
          exact ih _ (z.2 (by omega)) (mask:=bs) (by omega)

def inspectPlan (ids : Word) (B : Nat) (xs : Word) (e T i : Nat) (mask : List Bool) :=
  simulate (reply ids B i) (program ids B xs e T) mask

theorem inspectLaw (h : Below (visible ids) B) (m : Many (visible ids))
    (l : Listed (visible ids) B xs) (d : xs.Nodup) (u : i∈xs) (r : mask.count true≤e) :
    let out := inspectPlan ids B xs e T i mask
    out.1=i ∧ out.2.length≤trials ids xs e ∧ Spaced (max B T) out.2 := by
  obtain ⟨s,a⟩ := runLaw h m l d e T
  have y := robust (a i u) r
  exact ⟨y.1,y.2,spaced s⟩

#print axioms robust
#print axioms inspectLaw
end ForkPlan
end Envelope
