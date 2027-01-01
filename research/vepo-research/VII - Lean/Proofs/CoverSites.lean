import CoverGap
namespace Envelope
namespace HistoryCover
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q : Word → Prop} {F f D : Nat → Nat} {B d k m i j n a b c x y z t : Nat}

open HistoryShape FixedProbe

variable {on b' : Bool}

theorem centerRow (p : x∈w) : menu w on x (center w) n ↔ on=true ∧ n=base w := by
  constructor
  · rintro ⟨_,q⟩
    have := middle p
    rcases q with ⟨e,_⟩|⟨s,_,t⟩|⟨i,_,b,e,_⟩
    · omega
    · exact ⟨s,t⟩
    have := later w i b
    omega
  exact fun q => ⟨p,.inr (.inl ⟨q.1,rfl,q.2⟩)⟩

theorem rivalRow (p : x∈w) (a : i∈w) :
    menu w on x (rival w i b') n ↔ n=fee w i b' x := by
  constructor
  · rintro ⟨_,q⟩
    have := middle p
    have := later w i b'
    rcases q with ⟨e,_⟩|⟨_,e,_⟩|⟨j,_,b,e,t⟩
    · omega
    · omega
    obtain ⟨rfl,rfl⟩ := separate e
    exact t
  exact fun q => ⟨p,.inr (.inr ⟨_,a,_,rfl,q⟩)⟩

theorem centerSum (s : v⊆w) :
    Sum (menu w true) v (center w) n ↔ n=v.length*base w := by
  induction v generalizing n with
  | nil => simp [Sum]
  | cons x v ih =>
    have t : v⊆w := fun _ m => s (List.mem_cons_of_mem _ m)
    simp only [Sum,centerRow (s (List.mem_cons_self ..)),ih t,List.length_cons,Nat.succ_mul]
    simp [Nat.add_comm]

theorem rivalSum (s : v⊆w) (a : i∈w) :
    Sum (menu w on) v (rival w i b') n ↔ n=(v.map (fee w i b')).sum := by
  induction v generalizing n with
  | nil => simp [Sum]
  | cons x v ih =>
    have t : v⊆w := fun _ m => s (List.mem_cons_of_mem _ m)
    simp only [Sum,rivalRow (s (List.mem_cons_self ..)) a,ih t]
    simp

theorem fees (w v : Word) (i : Nat) :
    (v.map (fee w i true)).sum+v.length*w.count i =
      v.length*base w+w.length*v.count i ∧
    (v.map (fee w i false)).sum+w.length*v.count i =
      v.length*base w+v.length*w.count i := by
  have := List.count_le_length (a:=i) (l:=w)
  induction v with
  | nil => simp
  | cons x v ih =>
    simp only [List.map_cons,List.sum_cons,List.length_cons,Nat.succ_mul,List.count_cons]
    by_cases e : x=i
    · subst x
      simp [fee,base,Nat.mul_add] at *
      omega
    simp [fee,base,e] at *
    omega

#print axioms centerSum
#print axioms rivalSum
#print axioms fees
end HistoryCover
end Envelope
