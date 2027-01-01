import LimitedNeed
namespace Envelope
namespace ForkLimited
open RankedFork AuditWalk ForkClass ForkHorizon
variable {ids w hs : Word} {es : Edges} {a b x y z c d i B h k m n : Nat} {tests : List Word}

def Charge (i h k : Nat) (job w : Word) :=
  ∃ x y, x≠y ∧ job=ask x y (span i h k x y) ∧ Need i h k x y w

theorem conflict {u v : Word} (t : 2≤k) (l : 1≤h)
    (a : Charge i h k u w) (b : Charge i h k v w) : u.Perm v := by
  obtain ⟨x,y,d,rfl,p⟩ := a
  obtain ⟨x',y',d',rfl,q⟩ := b
  have a := p.1.2.2 x' q.1.1
  have b := p.1.2.2 y' q.1.2.1
  have : x'=x ∧ y'=y ∨ x'=y ∧ y'=x := by omega
  rcases this with ⟨rfl,rfl⟩|⟨rfl,rfl⟩
  · exact .refl _
  rw [sharedOnly t l p q,sharedOnly t l q p]
  exact .swap _ _ _

theorem count {jobs : List Word} (t : 2≤k) (l : 1≤h) (d : jobs.Pairwise Distinct)
    (a : ∀ u∈jobs, ∃ w∈tests, Charge i h k u w) : jobs.length≤tests.length := by
  induction jobs generalizing tests with
  | nil => simp
  | cons u us ih =>
    obtain ⟨f,g⟩ := List.pairwise_cons.mp d
    obtain ⟨v,b,p⟩ := a u List.mem_cons_self
    have s : ∀ w∈us, ∃ z∈tests.erase v, Charge i h k w z := by
      intro w m
      obtain ⟨z,r,q⟩ := a w (List.mem_cons_of_mem _ m)
      have e : z≠v := by
        rintro rfl
        exact f w m (conflict t l p q)
      exact ⟨z,(List.mem_erase_of_ne e).mpr r,q⟩
    have := ih g s
    rw [List.length_erase_of_mem b] at this
    have : 0<tests.length := List.length_pos_of_mem b
    simp only [List.length_cons]
    omega

theorem optimal (d : ids.Nodup) (u : Below (visible ids) B) (v : i∉ids) (r : i<B)
    (t : 2≤k) (l : 1≤h) (s : Certifies ids B i h k tests) :
    (schedule ids i h k).length ≤ tests.length := by
  apply count (i:=i) t l (unique d t)
  intro j m
  obtain ⟨x,a,y,b,f,rfl⟩ := shaped d t m
  obtain ⟨w,p,q⟩ := demand ⟨u,r,v,a,b,f⟩ l t s
  exact ⟨w,p,x,y,f,rfl,q⟩

#print axioms conflict
#print axioms optimal
end ForkLimited
end Envelope
