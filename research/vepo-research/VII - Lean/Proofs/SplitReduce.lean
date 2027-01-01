import SplitForm
namespace Envelope
namespace HistorySplit
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryBinary

theorem reduce (p : 0<a) (h : a<b) (l : a+b≤d) :
    ∃ i j t, word i j∈pairs d ∧ 0<i ∧ i<j ∧ a=t*i ∧ b=t*j := by
  let g := Nat.gcd a b
  have e : 0<g := Nat.gcd_pos_of_pos_left _ p
  have x : g*(a/g)=a := Nat.mul_div_cancel' (Nat.gcd_dvd_left _ _)
  have y : g*(b/g)=b := Nat.mul_div_cancel' (Nat.gcd_dvd_right _ _)
  have m : 0<a/g := Nat.pos_of_mul_pos_left (by rwa [x] : 0<g*(a/g))
  have n : a/g<b/g := Nat.lt_of_mul_lt_mul_left (by rwa [x,y] : g*(a/g)<g*(b/g))
  refine ⟨_,_,g,member.mpr ⟨_,_,m,n,?_,(Nat.coprime_div_gcd_div_gcd e).gcd_eq_one,rfl⟩,
    m,n,x.symm,y.symm⟩
  exact Nat.le_trans (Nat.add_le_add (Nat.div_le_self _ _) (Nat.div_le_self _ _)) l

theorem scaling (a b t x y : Nat) :
    Ratio (List.replicate a x ++ List.replicate b y)
      (List.replicate (t*a) x ++ List.replicate (t*b) y) := by
  intro i
  simp only [List.length_append,List.length_replicate,List.count_append,List.count_replicate,
    ← Nat.mul_add]
  split <;> split <;> simp [Nat.mul_add,Nat.mul_comm,Nat.mul_left_comm]

theorem scaled (z : a=t*i) (r : b=t*j)
    (q : 0<i) (u : i≤j)
    (s : (List.replicate a x ++ List.replicate b y).Perm w) : Matches (word i j) w := by
  let f := fun v : Nat => if v=0 then x else y
  refine ⟨_,.inl rfl,both q (by omega),f,?_⟩
  intro k
  rw [← s.count_eq,← s.length_eq,z,r]
  simpa only [word,List.map_append,List.map_replicate,f,ite_true,show (1=0) = False by decide,
    ite_false] using scaling i j t x y k

#print axioms reduce
#print axioms scaling
#print axioms scaled
end HistorySplit
end Envelope
