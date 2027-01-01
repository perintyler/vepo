import ForkCharges
namespace Envelope
namespace Arms
variable {E : Extension} {w : Word} {x c n m e d k q M D : Nat}

def EnoughF (d m M q : Nat) := Enough d m M ∧ 0 < q ∧
  (q < m-1 → m*d+m < (m-1)*(M-m)+q)

theorem deficit {a b v : Nat} (g : a < b-1) (pos : 2 ≤ v) :
    a*v+b ≤ (b-1)*v+a := by
  have lo := Nat.mul_le_mul_left (b-1-a) pos
  rw [Nat.sub_mul (b-1) a v,Nat.mul_two] at lo
  omega

theorem forkNeed (l : Legal tips E) (budget : Size E M) (g : Forks E q)
    (s : Separate tips (arms d) E) (t : Separate tips (arms e) E) (a : 0 < e)
    (f : Free (Path E (arms d)) w) (h : 2 ≤ w.length) (nc : c ≠ 2)
    (b : Best (Path E (arms d)) w c n) (r : Best (Path E (arms e)) w 2 m) :
    EnoughF e w.length M q := by
  have en := necessary l budget s t f h nc b r
  have fresh := inputs nc f h b.1
  have cmp := r.2 c n (fixed nc b.1)
  unfold Before at cmp
  have bm : w.length + (M-w.length) = M := by have := en.1;omega
  obtain ⟨v,le,strict,short,cap⟩ := caps (k:=M-w.length) l s nc f h (bm.symm ▸ budget :
    Size E (w.length+(M-w.length))) b
  have lo := rootCost t fresh r.1
  rw [Nat.mul_succ] at lo
  have cost := Nat.mul_le_mul_left w.length a
  rw [Nat.mul_one] at cost
  have pos : 2 ≤ v := by
    apply Nat.le_of_not_gt
    intro small
    have := Nat.mul_le_mul_left (w.length-1) (show v ≤ 1 by omega)
    rw [Nat.mul_one] at this
    omega
  have up := Nat.mul_le_mul_left (w.length-1) le
  have gap : m+(w.length-1)*v < n+(w.length-1)*(M-w.length) := by
    rcases strict with lt|lt
    · have := Nat.mul_le_mul_left (w.length-1) (show v+1 ≤ M-w.length from lt)
      rw [Nat.mul_succ] at this
      omega
    omega
  obtain ⟨u,split⟩ := forkSplit g f.1 fresh
  refine ⟨en,?_⟩
  rcases split with lt|inside
  · have lim := sharedLimit t nc fresh short (by omega) h cap b.1 r.1
    exact ⟨by omega,fun _ => by omega⟩
  have lim := localCost t nc fresh f short inside (fun _ y => y) b.1 r.1
  have bound := Nat.mul_le_mul_right v u
  constructor
  · by_cases zero : q=0
    · rw [zero,Nat.zero_mul] at bound
      omega
    omega
  intro y
  have := deficit y pos
  omega

theorem forkChange (l : Legal tips E) (budget : Size E M) (g : Forks E q)
    (s : Separate tips (arms d) E) (t : Separate tips (arms e) E)
    (a : 0 < D) (v : D ≤ d) (u : D ≤ e)
    (f : Free (Path E (arms d)) w) (p : Picks (Path E (arms d)) w c)
    (no : ¬ Picks (Path E (arms e)) w c) : EnoughF D w.length M q := by
  have mono {i} (le : D ≤ i) (c : EnoughF i w.length M q) :
      EnoughF D w.length M q := by
    have := Nat.mul_le_mul_left w.length le
    exact ⟨⟨c.1.1,Nat.lt_of_le_of_lt this c.1.2⟩,c.2.1,fun z => by have := c.2.2 z;omega⟩
  obtain ⟨h,n,b⟩ := p
  obtain ⟨_,y⟩ := feasible (e:=e) b.1
  obtain ⟨i,m,r⟩ := attain y
  have neq : i ≠ c := by rintro rfl; exact no ⟨h,m,r⟩
  by_cases root : c=2
  · subst c
    have eq := (maximaEq e d E w).trans (fixedMax f)
    have fr := freeMax (Path E (arms e)) w
    rw [eq] at fr
    exact mono v (forkNeed l budget g t s (by omega) fr h neq r b)
  by_cases other : i=2
  · subst i
    exact mono u (forkNeed l budget g s t (by omega) f h root b r)
  have A := b.2 i m (fixed other r.1)
  have B := r.2 c n (fixed root b.1)
  unfold Before at A B
  omega

#print axioms forkNeed
#print axioms forkChange
end Arms
end Envelope
