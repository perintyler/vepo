import PartialGraph
namespace Envelope
namespace Pending
variable {K G H : Edge} {I U : Nat → Prop} {x y d z a b n m : Nat} {w : Word}

theorem direct (u : U y) (r : ¬ Reach (Walk K) x y) :
    Walk (star K U x) y x 1 := .next (.inr ⟨u,rfl,r⟩) (.stay _)

theorem shortcut (p : Partial I U K) (c : Completion I U K G)
    (i : I y) (r : Walk G y x n) :
    ∃ b, Walk (star K U x) y x b ∧ b≤n := by
  induction r with
  | stay => exact ⟨0,.stay _,Nat.le_refl _⟩
  | @next y j x n e q ih =>
    rcases c.fixed y j i e with old|u
    · obtain ⟨b,a,h⟩ := ih (p.internal y j old).2
      exact ⟨b+1,.next (.inl old) a,by omega⟩
    · refine ⟨1,direct u ?_,by omega⟩
      rintro ⟨b,s⟩
      exact c.acyclic y (n+b) (.next e (chain q (preserve c.keep s)))

theorem possibleReach (p : Partial I U K) (i : I y) :
    (∃ G, Completion I U K G ∧ Reach (Walk G) y x) ↔ Reach (Walk (star K U x)) y x := by
  constructor
  · rintro ⟨_,c,_,s⟩
    obtain ⟨a,q,_⟩ := shortcut p c i s
    exact ⟨a,q⟩
  · exact fun h => ⟨_,legal p x,h⟩

theorem relative (p : Partial I U K) (c : Completion I U K G)
    (i : I y) (r : Walk G y x n) :
    ∃ b, Walk (star K U x) y x b ∧ b≤n ∧
    ∀ d m, Walk (star K U x) y d m → ∃ l, Walk G y d l ∧ l+b≤m+n := by
  obtain ⟨s,q,v⟩ := shortcut p c i r
  obtain ⟨b,u,l⟩ := least (p:=Walk (star K U x) y x) ⟨s,q⟩
  have le := Nat.le_trans (l _ q) v
  refine ⟨b,u,le,?_⟩
  intro d m h
  rcases firstEdge h with knownPath|⟨j,a,k,f,z,no,t,e⟩
  · exact ⟨m,preserve c.keep knownPath,by omega⟩
  · have bound := l (a+1) (chain (preserve (legal p x).keep f) (direct z no))
    exact ⟨n+k,chain r (preserve c.keep t),by omega⟩

theorem relativeSum (p : Partial I U K) (c : Completion I U K G)
    (i : Over I w) (r : Sum (Walk G) w x n) :
    ∃ b, Sum (Walk (star K U x)) w x b ∧ b≤n ∧
    ∀ d m, Sum (Walk (star K U x)) w d m → ∃ l, Sum (Walk G) w d l ∧ l+b≤m+n := by
  induction w generalizing n with
  | nil =>
    exact ⟨0,rfl,Nat.zero_le _,fun d m s => ⟨m,s,by omega⟩⟩
  | cons y w ih =>
    obtain ⟨j,k,l,f,e⟩ := r
    obtain ⟨a,s,h,t⟩ := relative p c (i y (by simp)) l
    obtain ⟨b,u,v,z⟩ := ih (fun _ m => i _ (List.mem_cons_of_mem y m)) f
    refine ⟨a+b,⟨_,_,s,u,rfl⟩,by omega,?_⟩
    rintro d m ⟨q,r,g,j',w'⟩
    obtain ⟨l',o,l1⟩ := t d q g
    obtain ⟨m',r',l2⟩ := z d r j'
    exact ⟨l'+m',⟨_,_,o,r',rfl⟩,by omega⟩

theorem winner (p : Partial I U K) (c : Completion I U K G)
    (i : Over I w) (r : Best (Walk G) w x n) :
    ∃ b, Best (Walk (star K U x)) w x b ∧ b≤n := by
  obtain ⟨b,z,h,f⟩ := relativeSum p c i r.1
  refine ⟨b,⟨z,?_⟩,h⟩
  intro d m s
  obtain ⟨q,t,l⟩ := f d m s
  have a := r.2 _ _ t
  unfold Before at *
  omega

theorem possiblePick (p : Partial I U K) (i : Over I w) :
    (∃ G, Completion I U K G ∧ Picks (Walk G) w x) ↔ Picks (Walk (star K U x)) w x := by
  constructor
  · rintro ⟨_,c,l,_,h⟩
    obtain ⟨b,z,_⟩ := winner p c i h
    exact ⟨l,b,z⟩
  · exact fun z => ⟨_,legal p x,z⟩

#print axioms possibleReach
#print axioms relativeSum
#print axioms possiblePick
end Pending
end Envelope
