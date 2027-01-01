import LiveTargets
namespace Envelope
namespace Residual
open Prefix MaxKey Copies
variable {H : Row} {I : Nat → Prop} {u v w : Word} {x y i j n k c B : Nat}

def ramp (B x y k : Nat) : Extension where
  fresh z := B ≤ z ∧ z ≤ B+k
  parents z :=
    let a := if z=B then x else z-1
    if z=B+k then [a,y] else [a]

def Simple (E : Extension) := Arms.Binary E ∧ Arms.Forks E 1

theorem permitted (ix : I x) (iy : I y) (B k : Nat) :
    Legal I (ramp B x y k) ∧ Simple (ramp B x y k) := by
  refine ⟨⟨⟨B+k+1,fun _ h => Nat.lt_succ_of_le h.2⟩,id,?_⟩,?_,?_⟩
  · rintro z ⟨a,b⟩ t h
    have step : t=(if z=B then x else z-1) ∨ t=y := by
      simp only [ramp] at h
      split at h <;> simp at h <;> grind
    rcases step with rfl|rfl
    · split
      · exact .inl ix
      exact .inr ⟨⟨by omega,by omega⟩,by simp;omega⟩
    exact .inl iy
  · intro z _
    simp only [ramp]
    split <;> simp
  · refine ⟨[B+k],by simp,?_⟩
    rintro z _ ⟨a,m,b,h,ne⟩
    by_cases e : z=B+k
    · simp [e]
    simp [ramp,e] at m h
    exact False.elim (ne (m.trans h.symm))

theorem apart (h : Bound I H B) : Separate I H (ramp B x y k) :=
  ⟨fun _ a f => Nat.not_le_of_gt (h.visible _ a) f.1,
    fun _ _ _ t => ⟨(h.row _ _ _ t).1,fun f => Nat.not_le_of_gt (h.row _ _ _ t).2 f.1⟩⟩

def Toll (H : Row) (x c d n : Nat) := ∃ m, H x c m ∧ n=m+d

theorem chain (h : Bound I H B) (ix : I x) (l : i<k) (a : c<B) :
    Path (ramp B x y k) H (B+i) c n ↔ Toll H x c (i+1) n := by
  induction i generalizing n with
  | zero =>
    rw [branch (apart h) ⟨by omega,by omega⟩]
    have ps : (ramp B x y k).parents B=[x] := by simp [ramp,Nat.ne_of_gt l]
    simp [ps,show c ≠ B by omega,fromOld (apart h) ix,Toll]
  | succ i ih =>
    rw [branch (apart h) ⟨by omega,by omega⟩]
    have ps : (ramp B x y k).parents (B+(i+1))=[B+i] := by
      simp [ramp,← Nat.add_assoc,show B+i+1≠B+k by omega,show B+i+1≠B by omega]
    simp only [ps,List.mem_singleton,exists_eq_left,ih (by omega)]
    constructor
    · rintro (t|⟨j,⟨m,z,rfl⟩,rfl⟩)
      · omega
      exact ⟨m,z,by omega⟩
    rintro ⟨m,z,rfl⟩
    exact .inr ⟨_,⟨m,z,rfl⟩,by omega⟩

theorem choice (h : Bound I H B) (ix : I x) (iy : I y) (a : c<B) :
    Path (ramp B x y k) H (B+k) c n ↔ Toll H x c (k+1) n ∨ Toll H y c 1 n := by
  rw [branch (apart h) ⟨by omega,by omega⟩]
  cases k with
  | zero =>
    have ps : (ramp B x y 0).parents B=[x,y] := by simp [ramp]
    simp [ps,show c ≠ B by omega,fromOld (apart h) ix,fromOld (apart h) iy,Toll]
  | succ k =>
    have ps : (ramp B x y (k+1)).parents (B+(k+1))=[B+k,y] := by simp [ramp,← Nat.add_assoc,show B+k+1≠B by omega]
    simp only [ps,List.mem_cons,List.not_mem_nil,or_false]
    constructor
    · rintro (t|⟨_,rfl|rfl,j,p,rfl⟩)
      · omega
      · obtain ⟨m,z,rfl⟩ := (chain h ix (by omega : k < k+1) a).mp p
        exact .inl ⟨m,z,by omega⟩
      exact .inr ⟨j,(fromOld (apart h) iy).mp p,rfl⟩
    rintro (⟨m,z,rfl⟩|⟨m,z,rfl⟩)
    · exact .inr ⟨_,.inl rfl,_,(chain h ix (by omega : k<k+1) a).mpr ⟨m,z,rfl⟩,by omega⟩
    exact .inr ⟨y,.inr rfl,m,.old z,rfl⟩

#print axioms choice
end Residual
end Envelope
