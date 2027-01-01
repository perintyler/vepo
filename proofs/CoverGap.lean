import CoverEnable
namespace Envelope
namespace HistoryCover
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q : Word → Prop} {F f D : Nat → Nat} {B d k m i j n a b c x y z t : Nat}

open HistoryShape FixedProbe

def center (w : Word) := w.sum+1

def rival (w : Word) (i : Nat) (b : Bool) := center w+1+2*i+b.toNat

def base (w : Word) := w.length+1

def fee (w : Word) (i : Nat) (b : Bool) (x : Nat) :=
  let value := if x=i then w.length else 0
  if b then base w + value - w.count i else base w + w.count i - value

def menu (w : Word) (on : Bool) : Row := fun x c n =>
  x∈w ∧ ((c=x ∧ n=0) ∨
    (on=true ∧ c=center w ∧ n=base w) ∨
    ∃ i∈w, ∃ b, c=rival w i b ∧ n=fee w i b x)

def members (w : Word) := fun i => i∈w

theorem middle (p : i∈w) : i<center w :=
  Nat.lt_succ_of_le (limit p)

theorem later (w : Word) (i : Nat) (b : Bool) : center w<rival w i b := by
  unfold rival;omega

theorem separate {b' b'' : Bool} (h : rival w i b'=rival w j b'') : i=j ∧ b'=b'' := by
  cases b' <;> cases b'' <;> simp [rival] at * <;> omega

theorem positive (w : Word) (i : Nat) (b : Bool) (x : Nat) : 0<fee w i b x := by
  have := List.count_le_length (a:=i) (l:=w)
  unfold fee base
  dsimp only
  split <;> split <;> omega

theorem bounds (w : Word) (on : Bool) :
    Bound (members w) (menu w on) (center w+2*w.sum+3) := by
  refine ⟨fun x p => Nat.lt_of_lt_of_le (middle p) (by omega),?_⟩
  rintro x c n ⟨p,t⟩
  refine ⟨p,?_⟩
  have := middle p
  rcases t with ⟨rfl,_⟩|⟨_,rfl,_⟩|⟨i,u,b,rfl,_⟩
  · omega
  · omega
  have := limit u
  have := Bool.toNat_le b
  unfold rival
  omega

theorem unit (w : Word) (on : Bool) : UnitRows (members w) (menu w on) := by
  refine ⟨fun x p => ⟨p,.inl ⟨rfl,rfl⟩⟩,?_⟩
  rintro x c ⟨p,t⟩
  rcases t with ⟨rfl,_⟩|⟨_,rfl,e⟩|⟨i,u,b,rfl,e⟩
  · rfl
  · unfold base at e;omega
  have := positive w i b x
  omega

theorem reaches (w : Word) : Leaves.ReachEq (members w) (menu w true) (menu w false) := by
  intro x y u v
  constructor
  · rintro ⟨n,p,t⟩
    have := middle v
    rcases t with q|⟨_,e,_⟩|q
    · exact ⟨_,p,.inl q⟩
    · omega
    exact ⟨_,p,.inr (.inr q)⟩
  rintro ⟨n,p,t⟩
  rcases t with q|⟨e,_⟩|q
  · exact ⟨_,p,.inl q⟩
  · contradiction
  exact ⟨_,p,.inr (.inr q)⟩

#print axioms positive
#print axioms bounds
#print axioms unit
#print axioms reaches
end HistoryCover
end Envelope
