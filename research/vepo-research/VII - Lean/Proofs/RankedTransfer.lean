import RankedWorld
namespace Envelope
namespace RankedFork
open AuditWalk Leaves
variable {I : Nat → Prop} {ids w xs : Word} {a b i j x y c n m B d k e T : Nat} {E : Extension}

theorem hiddenPath (l : Late B E) (v : World I B i) (t : i<B) (s : j<B)
    (p : Path E (row I B i) x c n) (u : c=i) : Path E (row I B j) x j n := by
  induction p with
  | old h =>
    rcases h with ⟨a,⟨f,_⟩|⟨_,_,g⟩⟩
    · exact (v.2 ((f.trans u) ▸ a)).elim
    exact .old ⟨a,.inr ⟨s,rfl,g⟩⟩
  | self f => have := l _ f;omega
  | step f m _ ih => exact .step f m (ih u)

theorem hiddenSum (l : Late B E) (v : World I B i) (t : i<B) (s : j<B)
    (p : Sum (Path E (row I B i)) w i n) : Sum (Path E (row I B j)) w j n := by
  induction w generalizing n with
  | nil => exact p
  | cons _ _ ih =>
    obtain ⟨_,_,g,r,rfl⟩ := p
    exact ⟨_,_,hiddenPath l v t s g rfl,ih r,rfl⟩

theorem ascend (l : Late B E) (v : World I B i) (z : World I B j)
    (a : I c) (r : i<B) (o : c≤i → c≤j)
    (p : Picks (Path E (row I B i)) w c) : Picks (Path E (row I B j)) w c := by
  obtain ⟨t,n,h,f⟩ := p
  refine ⟨t,n,commonSum h (fun u _ => v.2 (u ▸ a)),?_⟩
  intro y m g
  by_cases u : y=j ∧ j<B
  · obtain ⟨rfl,b⟩ := u
    have := f i m (hiddenSum l z b r g)
    unfold Before at *
    omega
  exact f y m (commonSum g (fun h b => u ⟨h,b⟩))

theorem outside (l : Late B E) (a : ¬I c) (u : c<B)
    (p : Path E (row I B i) x c n) : c=i := by
  induction p with
  | old t =>
    rcases t with ⟨v,⟨rfl,_⟩|⟨_,r,_⟩⟩
    · contradiction
    exact r
  | self f => have := l _ f;omega
  | step _ _ _ ih => exact ih a u

#print axioms ascend
#print axioms outside
end RankedFork
end Envelope
