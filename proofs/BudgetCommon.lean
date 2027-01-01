import BudgetRoutes
namespace Envelope
namespace HistoryCaps
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {B d k m i j n a b c x y z t : Nat}

variable {D : Nat → Nat} {b' : Bool}

theorem oldTip (h : Bound I H B) (ix : I x) (l : c<B) :
    Path (rails I B k a D) H (tip B k x) c n ↔ ∃ t,H x c t ∧ n=t+1 := by
  rw [fromTip h ix]
  constructor
  · rintro (⟨e,_⟩|r|⟨t,_,p,rfl⟩)
    · unfold tip at e; omega
    · exact r
    have := (railRange (B:=B) (b':=decide (x=a)) p).1
    omega
  exact fun z => .inr (.inl z)

theorem rootTip (h : Bound I H B) (ix : I x) :
    Path (rails I B k a D) H (tip B k x) B n ↔ n=min k (D x)+1 := by
  rw [fromTip h ix]
  constructor
  · rintro (⟨e,_⟩|⟨t,r,_⟩|⟨t,e,_,z⟩)
    · unfold tip at e;omega
    · have := (h.row _ _ _ r).2
      omega
    unfold rail at z
    have := Bool.toNat_le (decide (x=a))
    split at z <;> omega
  exact fun e => .inr (.inr ⟨0,by omega,by omega,by simp [rail]⟩)

theorem two (h : Bound I H B) (o : Over I w) (mx : x∈w) (my : y∈w) (z : x≠y)
    (p : Sum (Path (rails I B k x D) H) (w.map (tip B k)) c n) : c≤B := by
  obtain ⟨_,q⟩ := Copies.common p _ (List.mem_map_of_mem mx)
  obtain ⟨_,r⟩ := Copies.common p _ (List.mem_map_of_mem my)
  rw [fromTip h (o x mx)] at q
  rw [fromTip h (o y my)] at r
  simp only [decide_true,eq_self,decide_eq_false (Ne.symm z)] at q r
  rcases q with ⟨u,_⟩|⟨_,s,_⟩|⟨i,_,li,u⟩
  · rcases r with ⟨v,_⟩|⟨_,s,_⟩|⟨j,_,lj,v⟩
    · unfold tip at *;omega
    · exact Nat.le_of_lt (h.row _ _ _ s).2
    have := (railRange (B:=B) (b':=false) (Nat.le_trans lj (Nat.min_le_left _ _))).2
    unfold tip at u;omega
  · exact Nat.le_of_lt (h.row _ _ _ s).2
  rcases r with ⟨v,_⟩|⟨_,s,_⟩|⟨j,_,lj,v⟩
  · have := (railRange (B:=B) (b':=true) (Nat.le_trans li (Nat.min_le_left _ _))).2
    unfold tip at v;omega
  · exact Nat.le_of_lt (h.row _ _ _ s).2
  simp [rail] at u v
  split at u <;> split at v <;> omega

#print axioms two
#print axioms rootTip
end HistoryCaps
end Envelope
