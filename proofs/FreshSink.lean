import StarWinner
namespace Envelope
namespace Pending
variable {K G H : Edge} {I U : Nat → Prop} {x y d z a b n m : Nat} {w : Word}

theorem exterior (p : Partial I U K) (out : ¬I x) (r : Walk K x d n) : x=d ∧ n=0 := by
  cases r with
  | stay => exact ⟨rfl,rfl⟩
  | next e _ => exact False.elim (out (p.internal _ _ e).1)

theorem freshRival (p : Partial I U K) (out : ¬I x) (ne : d≠x)
    (r : Walk (star K U x) y d n) : Walk K y d n := by
  rcases firstEdge r with k|⟨_,_,_,_,_,_,j,_⟩
  · exact k
  exact False.elim (ne (exterior p out j).1.symm)

theorem move (p : Partial I U K) (i : I y) (out : ¬I x) (other : ¬I z)
    (r : Walk (star K U x) y x n) : Walk (star K U z) y z n := by
  rcases firstEdge r with k|⟨u,l,b,h,a,_,q,e⟩
  · exact False.elim (out (inside p i k))
  have w := (exterior p out q).2
  have no : ¬Reach (Walk K) z u := by
    rintro ⟨_,v⟩
    exact other ((exterior p other v).1.symm ▸ p.pending _ a)
  rw [show n=l+1 by omega]
  exact chain (preserve (legal p z).keep h) (direct a no)

theorem reroute {H J : Row} (i : Over I w)
    (lift : ∀ y, I y → ∀ n, H y x n → J y z n) (s : Sum H w x n) :
    Sum J w z n := by
  induction w generalizing n with
  | nil => exact s
  | cons y w ih =>
    obtain ⟨l,m,a,b,e⟩ := s
    exact ⟨l,m,lift y (i y (by simp)) _ a,ih (fun j h => i j (by simp [h])) b,e⟩

theorem leastFresh (p : Partial I U K) (i : Over I w) (out : ¬I x)
    (other : ¬I z) (early : z≤x) (h : Picks (Walk (star K U x)) w x) :
    Picks (Walk (star K U z)) w z := by
  obtain ⟨l,n,s,t⟩ := h
  refine ⟨l,n,reroute i (fun _ a _ r => move p a out other r) s,?_⟩
  intro d m r
  by_cases eq : d=z
  · subst d
    have v := t x m (reroute i (fun _ a _ u => move p a other out u) r)
    unfold Before at *
    omega
  · have v := t d m (reroute i
      (fun _ _ _ u => preserve (legal p x).keep (freshRival p other eq u)) r)
    unfold Before at *
    omega

theorem coreWinner (p : Partial I U K) (i : Over I w) (s : Picks (Walk K) w x) : I x := by
  obtain ⟨l,n,a,_⟩ := s
  cases w with
  | nil => simp at l
  | cons y _ =>
    obtain ⟨_,_,r,_⟩ := a
    exact inside p (i y (by simp)) r

theorem reflect (p : Partial I U K) (i : Over I w)
    (out : ¬I z) (early : ∀ y, ¬I y → z≤y)
    (test : ∀ x, I x ∨ x=z → Picks (Walk (star K U x)) w x → Picks (Walk K) w x)
    (c : Completion I U K G) (r : Picks (Walk G) w x) : Picks (Walk K) w x := by
  have w' := (possiblePick p i).mp ⟨G,c,r⟩
  by_cases a : I x
  · exact test x (.inl a) w'
  have u := leastFresh p i a out (early x a) w'
  exact False.elim (out (coreWinner p i (test z (.inr rfl) u)))

#print axioms leastFresh
#print axioms reflect
end Pending
end Envelope
