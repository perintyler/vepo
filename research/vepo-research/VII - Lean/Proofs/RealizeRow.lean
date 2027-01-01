import Histogram
namespace Occupancy
namespace Batch
variable {X Y : Type} {n k b : Nat}

theorem unused (xs : List Nat) : ∃ j, j∉xs := by
  have e : ∃ j, ∀ x∈xs, x<j := by
    induction xs with
    | nil => exact ⟨0,by simp⟩
    | cons x xs ih =>
      obtain ⟨j,l⟩ := ih
      exact ⟨x+j+1,List.forall_mem_cons.mpr ⟨by omega,fun y m => by have := l y m; omega⟩⟩
  obtain ⟨j,l⟩ := e
  exact ⟨j,fun m => Nat.lt_irrefl _ (l j m)⟩

theorem push {xs : List Nat} {j} (u : j∉xs) (k : Nat) :
    Cache.pack id (List.replicate (k+1) j++xs)=j::Cache.pack id xs := by
  induction k with
  | zero =>
    rw [List.replicate_succ,List.cons_append,Cache.pack]
    simp [member,u]
  | succ k ih =>
    rw [List.replicate_succ,List.cons_append,Cache.pack,ih]
    simp

theorem grow {xs : List Nat} {j} (u : j∉xs) (l : Bounded xs (k+1)) :
    let ys := List.replicate (k+1) j++xs
    Bounded ys (k+1) ∧ ∀ i, profile ys i=profile xs i+if k+1=i then 1 else 0 := by
  intro ys
  have c : ys.count j=k+1 := by simp [ys,List.count_eq_zero.mpr u]
  have d (x) (m : x∈xs) : ys.count x=xs.count x := by
    have e : j≠x := by rintro rfl; contradiction
    simp [ys,List.count_replicate,e]
  constructor
  · intro x m
    rcases List.mem_append.mp m with a|a
    · obtain ⟨_,rfl⟩ := List.mem_replicate.mp a; exact Nat.le_of_eq c
    · rw [d _ a]; exact l x a
  · intro i
    have e : Cache.pack id ys=j::Cache.pack id xs := push u k
    unfold profile bucket
    simp only [e,add,c]
    rw [Int.add_comm]
    apply congrArg (· + _)
    apply addExt
    intro x m
    simp only [d x ((member _ _).mp m)]

theorem several {xs : List Nat} (l : Bounded xs (k+1)) (m : Nat) :
    ∃ ys : List Nat, Bounded ys (k+1) ∧
      ∀ i, profile ys i=profile xs i+if k+1=i then (m:Int) else 0 := by
  induction m with
  | zero => exact ⟨xs,l,by simp⟩
  | succ m ih =>
    obtain ⟨ys,h,r⟩ := ih
    obtain ⟨j,p⟩ := unused ys
    obtain ⟨a,b⟩ := grow p h
    refine ⟨_,a,fun i => ?_⟩
    rw [b,r]
    split <;> omega

theorem realize {f : Row} (l : ∀ i≤k, 0≤f i) :
    ∃ xs : List Nat, Bounded xs k ∧ Same k (profile xs) f := by
  induction k with
  | zero => exact ⟨[],by simp [Bounded],fun _ a b => by omega⟩
  | succ k ih =>
    obtain ⟨xs,u,e⟩ := ih (fun i b => l i (by omega))
    have z : profile xs (k+1)=0 := by
      unfold profile bucket
      rw [addExt (g:=fun _ => 0) (fun x m => by
        have p := u x ((member _ _).mp m)
        simp [show xs.count x≠k+1 by omega]),constant,Int.mul_zero]
    have b : Bounded xs (k+1) := fun x m => Nat.le_succ_of_le (u x m)
    obtain ⟨ys,d,r⟩ := several b (f (k+1)).toNat
    refine ⟨ys,d,?_⟩
    intro i a t
    rw [r]
    split
    · next q =>
      subst i
      have := l (k+1) (by omega)
      omega
    · rw [e i a (by omega),Int.add_zero]
#print axioms realize
end Batch
end Occupancy
