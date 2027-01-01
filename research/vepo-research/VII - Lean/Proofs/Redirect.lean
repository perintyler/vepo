import Certainty
namespace Envelope
namespace Pending
variable {K G H : Edge} {I U : Nat → Prop} {x y d z a b n m : Nat} {w : Word}

def Terminal (K : Edge) (U : Nat → Prop) := ∀ x, U x → ∀ y, ¬K x y

theorem stationary (e : Terminal K U) (u : U x) (r : Walk K x y n) : x=y ∧ n=0 := by
  cases r with
  | stay => exact ⟨rfl,rfl⟩
  | next a _ => exact False.elim (e _ u _ a)

theorem unchanged (e : Terminal K U) (u : U x) (ne : d≠x)
    (r : Walk (star K U x) y d n) : Walk K y d n := by
  rcases firstEdge r with k|⟨_,_,_,_,_,_,j,_⟩
  · exact k
  exact False.elim (ne (stationary e u j).1.symm)

theorem landing (p : Partial I U K) (i : I y) (out : ¬I x)
    (r : Walk (star K U x) y x n) :
    ∃ q a, U q ∧ Walk K y q a ∧ n=a+1 := by
  rcases firstEdge r with k|⟨u,l,b,h,a,_,q,f⟩
  · exact False.elim (out (inside p i k))
  have z := (exterior p out q).2
  exact ⟨u,l,a,h,by omega⟩

theorem aim (p : Partial I U K) (e : Terminal K U) (i : I y) (out : ¬I x)
    (r : Walk (star K U x) y x n) (u : U z) :
    ∃ b, Walk (star K U z) y z b ∧ b≤n := by
  obtain ⟨q,a,s,l,f⟩ := landing p i out r
  by_cases eq : z=q
  · subst q; exact ⟨a,preserve (legal p z).keep l,by omega⟩
  have no : ¬Reach (Walk K) z q := fun ⟨_,v⟩ => eq (stationary e u v).1
  exact ⟨a+1,chain (preserve (legal p z).keep l) (direct s no),by omega⟩

theorem aimSum (p : Partial I U K) (e : Terminal K U) (i : Over I w) (out : ¬I x)
    (r : Sum (Walk (star K U x)) w x n) (u : U z) :
    ∃ b, Sum (Walk (star K U z)) w z b ∧ b≤n := by
  induction w generalizing n with
  | nil => exact ⟨0,rfl,Nat.zero_le _⟩
  | cons y w ih =>
    obtain ⟨_,_,s,t,f⟩ := r
    obtain ⟨a,h,l⟩ := aim p e (i y (by simp)) out s u
    obtain ⟨b,j,m⟩ := ih (fun _ a => i _ (by simp [a])) t
    exact ⟨a+b,⟨_,_,h,j,rfl⟩,by omega⟩

theorem redirect (p : Partial I U K) (e : Terminal K U) (i : Over I w) (out : ¬I x)
    (r : Sum (Walk (star K U x)) w x n) (d : Nat) :
    (∃ b, Sum (Walk K) w d b ∧ b+w.length≤n) ∨
    ∃ z b, z≠d ∧ U z ∧ Sum (Walk (star K U z)) w z b ∧ b<n := by
  induction w generalizing n with
  | nil => exact .inl ⟨0,rfl,Nat.zero_le _⟩
  | cons y w ih =>
    obtain ⟨_,_,s,t,f⟩ := r
    have iy := i y (by simp)
    have iw : Over I w := fun _ a => i _ (by simp [a])
    obtain ⟨q,a,u,h,l⟩ := landing p iy out s
    by_cases eq : q=d
    · subst q
      rcases ih iw t with ⟨b,j,m⟩|⟨z,b,ne,v,j,m⟩
      · exact .inl ⟨a+b,⟨_,_,h,j,rfl⟩,by rw [List.length_cons]; omega⟩
      obtain ⟨c,g,k⟩ := aim p e iy out s v
      exact .inr ⟨z,c+b,ne,v,⟨_,_,g,j,rfl⟩,by omega⟩
    obtain ⟨b,j,m⟩ := aimSum p e iw out t u
    exact .inr ⟨q,a+b,eq,u,⟨_,_,preserve (legal p q).keep h,j,rfl⟩,by omega⟩

#print axioms redirect
end Pending
end Envelope
