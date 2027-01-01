import CountKeys
namespace Occupancy
namespace Batch
variable {X Y : Type} {n k b : Nat}


def bucket (f : X → Nat) (xs : List X) (i : Nat) :=
  add xs (fun x => if f x=i then 1 else 0)

theorem select (i : Nat) (v : Row) (n : Nat) :
    sum n (fun j => (if i=j then (1:Int) else 0)*v j)=if i<n then v i else 0 := by
  induction n with
  | zero => simp [sum]
  | succ n ih =>
    rw [sum,ih]
    by_cases e : i=n
    · subst i; simp
    · simp [e]; split <;> split <;> omega

theorem collect (f : X → Nat) (xs : List X) (v : Row) (k : Nat)
    (h : ∀ x∈xs, f x≤k) :
    sum (k+1) (fun i => bucket f xs i*v i)=add xs (fun x => v (f x)) := by
  induction xs with
  | nil => simpa [bucket,add] using (times (k+1) 0 v)
  | cons x xs ih =>
    have e := h x (by simp)
    have p := ih (fun y l => h y (by simp [l]))
    unfold bucket at *
    simp only [add,Int.add_mul,plus,select,p]
    simp [show f x<k+1 by omega]

variable [DecidableEq X]
noncomputable def profile (xs : List X) := bucket (fun x => xs.count x) (Cache.pack id xs)
def Bounded (xs : List X) (k : Nat) := ∀ x∈xs, xs.count x≤k

theorem matchesDraws {xs : List X} (h : Bounded xs k) (b : Nat) :
    forecast k xs.length (profile xs) b=occupancy xs b := by
  rw [inclusion]
  exact collect (fun x => xs.count x) (Cache.pack id xs)
    (fun i => (xs.length:Int)^b-((xs.length:Int)-i)^b) k
    (fun x l => h x ((member xs x).mp l))

omit [DecidableEq X] in
theorem singleDraw (xs : List X) : occupancy xs 1=xs.length := by
  unfold occupancy
  rw [factor]
  have e (x : X) : (Cache.pack id [x]).length=1 := by simp [Cache.pack]
  simp [draws,add,e,constant]

theorem valid {xs : List X} (h : Bounded xs k) : Valid k xs.length (profile xs) := by
  refine ⟨?_,?_⟩
  · intro i _
    unfold profile bucket
    generalize Cache.pack id xs=ks
    induction ks with
    | nil => exact Int.le_refl _
    | cons x ks ih => rw [add]; split <;> omega
  · rw [← one k xs.length,matchesDraws h,singleDraw]

theorem tableLaw {xs ys : List X} (h : Bounded xs k) (u : Bounded ys k)
    (e : xs.length=ys.length) :
    (∀ b≤k, occupancy xs b=occupancy ys b) ↔ Same k (profile xs) (profile ys) := by
  rw [← recovery (T:=xs.length)]
  simp only [Match,← matchesDraws h,← matchesDraws u,e]

#print axioms matchesDraws
#print axioms tableLaw
end Batch
end Occupancy
