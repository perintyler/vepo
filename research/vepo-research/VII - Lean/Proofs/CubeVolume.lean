import FringeMixed
namespace Comparator
namespace Search
namespace Cube
open Transcript
variable {m n a b i j k : Nat} {ds : List Nat}

def detects (y : Grid ds) (x : Grid ds) := answer ds x y

def cnt (y : Grid ds) := (states ds).countP (detects y)

theorem axisCount (n j : Nat) :
    (List.finRange n).countP (fun i => decide (i.val+j<n))=n-j := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [List.finRange_succ,List.countP_cons,List.countP_map]
    have p : ((fun i : Fin (n+1) => decide (i.val+j<n+1)) ∘ Fin.succ) =
        (fun i : Fin n => decide (i.val+j<n)) := by
      funext i
      simp [Nat.succ_add]
    rw [p,ih]
    simp
    split <;> omega

theorem productCount (y : Level m) (z : Grid ds) :
    cnt (ds:=m::ds) (y,z)=(m+1-y.val)*cnt z := by
  rw [← axisCount]
  have aux (xs : List (Level m)) :
      (xs.flatMap (fun i => (states ds).map fun x => (i,x))).countP
        (detects (ds:=m::ds) (y,z)) =
      xs.countP (fun i => decide (i.val+y.val<m+1))*cnt z := by
    induction xs with
    | nil => simp
    | cons i xs ih =>
      rw [List.flatMap_cons,List.countP_append,ih,List.countP_map,List.countP_cons]
      by_cases p : i.val+y.val<m+1
      · simp [Function.comp_def,detects,answer,p,cnt,Nat.succ_mul]
        exact Nat.add_comm _ _
      simp [Function.comp_def,detects,answer,p]
  exact aux _

def join : (ds : List Nat) → Grid ds → Grid ds → Grid ds
  | [],_,_ => ()
  | _::ds,y,z => (max y.1 z.1, join ds y.2 z.2)

theorem meet (x y z : Grid ds) :
    detects (join ds y z) x=(detects y x && detects z x) := by
  induction ds with
  | nil => rfl
  | cons m ds ih =>
    have p := ih x.2 y.2 z.2
    unfold detects at *
    change (decide (x.1.val + (max y.1 z.1).val < m+1) && answer ds x.2 (join ds y.2 z.2)) = _
    simp only [answer,p]
    apply Bool.eq_iff_iff.mpr
    simp [Fin.val_max]
    constructor
    · rintro ⟨d,r,s⟩
      exact ⟨⟨by omega,r⟩,by omega,s⟩
    rintro ⟨⟨h,r⟩,l,s⟩
    exact ⟨by omega,r,s⟩

theorem shellCount (y z : Grid ds) :
    ((states ds).filter (fun x => !(detects y x))).countP (detects z) +
      cnt (join ds y z)=cnt z := by
  rw [cnt,cnt]
  generalize states ds = xs
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    cases a : detects y x <;> cases b : detects z x <;>
      simp [meet,a,b] <;> omega

#print axioms productCount
#print axioms shellCount
end Cube
end Search
end Comparator
