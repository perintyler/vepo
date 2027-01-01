import OverlapData
namespace Envelope
namespace Rewire
namespace Linear
variable {E F G D : Graph} {I P Q A C : Nat → Prop} {w : Word}
  {x y i j k d n a b c B t : Nat}
namespace Overlap
variable {u v : Bool}

theorem same (p : graph u x c n) (g : c=0 → x≠7 ∧ x≠8) : graph v x c n := by
  obtain ⟨h,a⟩ := p
  refine ⟨h,(lookup h).mpr ?_⟩
  have t := (lookup h).mp a
  rcases h with rfl|rfl|rfl|rfl <;> cases u <;> cases v <;>
    simp [paths,parents] at t ⊢ <;> grind

def left (u : Bool) : Nat := if u then 3 else 1
def right (u : Bool) : Nat := if u then 4 else 2

theorem single (p : graph u x 0 n) :
    ∃ a b, graph u x (left u) a ∧ graph u x (right u) b ∧
      a+b≤2*n ∧ (x=7 ∨ x=8 → a+b<2*n) := by
  obtain ⟨h,g⟩ := p
  have t := (lookup h).mp g
  simp only [graph,row,lookup h,h,true_and]
  rcases h with rfl|rfl|rfl|rfl <;> cases u <;>
    simp [paths,parents,left,right] at t ⊢ <;> omega

def extra (w : Word) := 7∈w ∨ 8∈w

theorem pair (p : Sum (graph u) w 0 n) :
    ∃ a b, Sum (graph u) w (left u) a ∧ Sum (graph u) w (right u) b ∧
      a+b≤2*n ∧ (extra w → a+b<2*n) := by
  induction w generalizing n with
  | nil => exact ⟨0,0,rfl,rfl,by omega,by simp [extra]⟩
  | cons x w ih =>
    obtain ⟨a,b,r,s,rfl⟩ := p
    obtain ⟨d,e,q,t,l,h⟩ := single r
    obtain ⟨f,g,v,z,c,u⟩ := ih s
    refine ⟨d+f,e+g,⟨_,_,q,v,rfl⟩,⟨_,_,t,z,rfl⟩,by omega,?_⟩
    simp [extra] at u ⊢
    grind

theorem clean (p : Best (graph u) w 0 n) : ¬extra w := by
  intro e
  obtain ⟨a,b,v,z,_,l⟩ := pair p.1
  have := l e
  have h := p.2 _ _ v
  have g := p.2 _ _ z
  unfold Before at *
  omega

theorem survives (p : Best (graph u) w c n) : Sum (graph v) w c n := by
  have g : c=0 → ¬extra w := by rintro rfl;exact clean p
  have s := p.1
  clear p
  induction w generalizing n with
  | nil => exact s
  | cons x w ih =>
    obtain ⟨a,b,r,t,rfl⟩ := s
    simp [extra] at g
    refine ⟨_,_,same r ?_,ih ?_ t,rfl⟩
    · grind
    unfold extra
    grind

theorem improve : Improves (graph u) (graph v) w := by
  intro c n h
  obtain ⟨_,_,b⟩ := attain h
  exact ⟨_,_,survives b,b.2 c n h⟩

theorem pure : Pure vis (graph u) (graph v) :=
  fun _ _ _ _ _ => ⟨transfer improve improve,transfer improve improve⟩

#print axioms pure
end Overlap
end Linear
end Rewire
end Envelope
