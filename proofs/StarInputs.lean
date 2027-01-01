import ChangeCost
namespace Envelope
namespace Arms
def fan (B j r : Nat) : Extension where
  fresh x := B ≤ x ∧ x ≤ B+(j+r)
  parents x := if x=B+j+r then [0] else if B+j ≤ x then [B+(j-1),1]
    else if x=B then [0] else [x-1]

def ports (B j r : Nat) := List.range' (B+j) r
def stars (B j r : Nat) := (B+j+r)::ports B j r
variable {B j r d x y c n : Nat}

theorem fanSep (b : 2 < B) : Separate tips (arms d) (fan B j r) :=
  separate (r:=j+r) b

theorem fanEdges (b : 2 < B) (p : 0 < j)
    (f : (fan B j r).fresh x) (m : y ∈ (fan B j r).parents x) :
    y < B+j ∧ y < x ∧ (tips y ∨ (fan B j r).fresh y) := by
  simp [fan,tips] at f m ⊢
  split at m
  · simp at m;omega
  · split at m
    · simp at m;omega
    · split at m <;> simp at m <;> omega

theorem fanLegal (b : 2 < B) (p : 0 < j) : Legal tips (fan B j r) := by
  refine ⟨(legal B (j+r)).1,id,fun x a y m => ?_⟩
  obtain ⟨_,lt,s⟩ := fanEdges b p a m
  exact s.imp_right (fun h => ⟨h,lt⟩)

theorem inStar (m : x ∈ stars B j r) :
    B+j ≤ x ∧ (fan B j r).fresh x := by
  simp [stars,ports,List.mem_range',fan] at m ⊢
  rcases m with h|⟨_,_,_⟩ <;> omega

theorem fanFree (b : 2 < B) (p : 0 < j) : Free (Path (fan B j r) (arms d)) (stars B j r) := by
  have fence {z i a} (w : Path (fan B j r) (arms d) z i a) : i ≤ 2 ∨ i=z ∨ i < B+j := by
    induction w with
    | old h =>
      simp [arms,tips] at h
      omega
    | self => omega
    | step f m _ ih =>
      have := fanEdges b p f m
      omega
  refine ⟨List.nodup_cons.mpr ⟨?_,List.nodup_range' 1⟩,?_⟩
  · simp [ports,List.mem_range']
  intro y a x _ ne reach
  obtain ⟨_,q⟩ := reach
  have := fence q
  have := (inStar a).1
  omega

theorem trunk (b : 2 < B) {i : Nat} (l : i < j) (a : c ≤ 2) :
    Path (fan B j r) (arms d) (B+i) c n ↔
    (c=0 ∧ n=i+1) ∨ (c=2 ∧ n=i+1+d) := by
  induction i generalizing n with
  | zero =>
    rw [branch (fanSep b) ⟨by omega,by omega⟩]
    have t : tips 0 := by unfold tips;omega
    have u : (fan B j r).parents (B+0) = [0] := by
      simp [fan,show B ≠ B+j+r by omega,show ¬ B+j ≤ B by omega]
    simp only [u,List.mem_singleton,exists_eq_left,fromOld (fanSep b) t,arms,t,true_and]
    constructor
    · rintro (v|⟨k,z,h⟩) <;> omega
    · intro v
      exact .inr ⟨n-1,by omega,by omega⟩
  | succ i ih =>
    rw [branch (fanSep b) ⟨by omega,by omega⟩]
    have u : (fan B j r).parents (B+(i+1)) = [B+i] := by
      unfold fan
      simp only [ite_eq_right (show B+(i+1) ≠ B+j+r by omega),
        ite_eq_right (show ¬ B+j ≤ B+(i+1) by omega),ite_eq_right (show B+(i+1) ≠ B by omega)]
      congr 1
    simp only [u,List.mem_singleton,exists_eq_left,ih (by omega)]
    constructor
    · rintro (v|⟨k,z,h⟩) <;> omega
    · intro v
      exact .inr ⟨n-1,by omega,by omega⟩

#print axioms fanFree
end Arms
end Envelope
