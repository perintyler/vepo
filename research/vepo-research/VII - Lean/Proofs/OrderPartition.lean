import OrderArea
namespace Envelope
namespace OrderedDepth
open RankedFork
variable {ids w xs ys zs bs : Word} {a b i j x y c n m B d k e T : Nat} {q : Test} {v : Bool}

theorem boundary (q : width n≤2^k) (p : 2^k<advance x n) (s : x≤2^k) :
    advance (2^k) n≤advance x n := by
  cases n with
  | zero => exact (Nat.not_le_of_gt p s).elim
  | succ n =>
    have b := q
    rw [width,Nat.pow_le_pow_iff_right (by decide : 1<2)] at b
    have v := Nat.dvd_sub (aligned (x:=x) (n:=n)) (Nat.pow_dvd_pow 2 b)
    have := Nat.le_of_dvd (Nat.sub_pos_of_lt p) v
    have t := shift (x:=0) q
    rw [Nat.zero_add,origin,width] at t
    omega

theorem partition (q : ∀ a∈xs, width a≤2^k) (u : x≤2^k)
    (s : finish x xs≤2^(k+1)) :
    ∃ ys zs, xs=ys++zs ∧ finish x ys≤2^k ∧ finish 0 zs≤2^k := by
  induction xs generalizing x with
  | nil => exact ⟨[],[],rfl,u,Nat.zero_le _⟩
  | cons a xs ih =>
    by_cases v : advance x a≤2^k
    · obtain ⟨ys,zs,f,l,r⟩ := ih (x:=advance x a)
        (fun _ w => q _ (List.mem_cons_of_mem _ w)) v s
      exact ⟨a::ys,zs,by simp [f],l,r⟩
    have e := boundary (q _ List.mem_cons_self) (Nat.lt_of_not_ge v) u
    have z : finish (2^k) (a::xs)≤finish x (a::xs) := monotone (xs:=xs) e
    have w := moved (x:=0) q
    rw [Nat.zero_add] at w
    rw [Nat.pow_succ] at s
    exact ⟨[],a::xs,rfl,u,by omega⟩

#print axioms boundary
#print axioms partition
end OrderedDepth
end Envelope
