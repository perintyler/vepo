import IncidenceFamily
namespace Envelope
namespace Rewire
namespace Incidence
variable {E F G R : Graph} {n k i j a b x y d c t l m B : Nat} {w : Word}
namespace Peak
variable {xs ys : Word}

def Relay (n : Nat) (E : Graph) (x : Nat) :=
  ∃ i<n, ∃ j<n, E (src i) x ∧ E x (dst n j)

def Limit (n m : Nat) (E : Graph) :=
  ∃ xs : Word, xs.length≤m ∧ ∀ x, Relay n E x → x∈xs

theorem capacity (r : Thin n R) (h : Equal n R E) (g : Limit n m E) :
    n+(neighbors n R (lost n E)).length ≤ m+(lost n E).length := by
  obtain ⟨xs,l,inc⟩ := g
  let ys := pick (List.range n) (Has n E)
  have a : ys.length ≤ (pick xs (Rich n E)).length := by
    apply count (R:=fun i x => E (src i) x ∧ Rich n E x)
      (distinct List.nodup_range _)
    · intro i m
      obtain ⟨p,x,e,t⟩ := pickLaw.mp m
      have b := t
      obtain ⟨j,q,_,_,_,f,_⟩ := b
      exact ⟨x,pickLaw.mpr ⟨inc x ⟨i,List.mem_range.mp p,j,q,e,f⟩,t⟩,e,t⟩
    intro i m j t x u v
    exact unique r h (List.mem_range.mp (pickLaw.mp m).1)
      (List.mem_range.mp (pickLaw.mp t).1) u.1 v.1 u.2
  have b : (neighbors n R (lost n E)).length ≤ (pick xs (fun x => ¬Rich n E x)).length := by
    apply count (R:=fun j x => E x (dst n j) ∧ ¬Rich n E x)
      (distinct List.nodup_range _)
    · intro j m
      obtain ⟨q,i,u,t⟩ := neighbor.mp m
      obtain ⟨p,v⟩ := mem.mp u
      obtain ⟨x,e,f⟩ := two h p q t
      have d : ¬Rich n E x := fun y => v ⟨x,e,y⟩
      exact ⟨x,pickLaw.mpr ⟨inc x ⟨i,p,j,q,e,f⟩,d⟩,f,d⟩
    intro i m j t x u v
    exact Classical.byContradiction fun z => u.2 ⟨i,(neighbor.mp m).1,j,(neighbor.mp t).1,z,u.1,v.1⟩
  have c : ys.length+(lost n E).length=n := by
    have e : lost n E=pick (List.range n) (fun x => ¬Has n E x) := by
      unfold lost pick
      apply List.filter_congr
      intro i _
      apply Bool.eq_iff_iff.mpr
      simp
    rw [e]
    exact (partition (List.range n) (Has n E)).trans List.length_range
  have d := partition xs (Rich n E)
  omega


#print axioms capacity
end Peak
end Incidence
end Rewire
end Envelope
