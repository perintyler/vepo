import CutAttain
namespace CutModel
namespace Selector
open Residue

def interface (k n : Nat) := k≤n ∧ n<wall k
def pattern (k : Nat) : Bits := fun n => decide ((n-k)%2=0)
def demand (k : Nat) : Test := fun i d => interface k i ∧ d=pattern k i

theorem obstruction (k : Nat) : ¬Allows (Best (price (files k))) (demand k) := by
  rintro ⟨x,p,h⟩
  obtain ⟨j,t,g⟩ := negative k p
  apply g
  constructor
  · exact h _ _ ⟨by unfold interface u wall;omega,by unfold pattern u;simp <;> omega⟩
  exact h _ _ ⟨by unfold interface v wall;omega,by unfold pattern v;simp <;> omega⟩

variable {l : Tests} {k : Nat}

theorem miss (a : l.length<2^(k+1)) :
    ∃ n, interface k n ∧ n∉l.map Prod.fst := by
  apply Classical.byContradiction
  intro c
  have t : List.range' k (2^(k+1)) ⊆ l.map Prod.fst := by
    intro n m
    obtain ⟨i,u,rfl⟩ := List.mem_range'.mp m
    apply Classical.byContradiction
    intro z
    rw [Nat.pow_succ] at u
    exact c ⟨_,by unfold interface wall;omega,z⟩
  have := (List.nodup_range' 1).length_le_of_subset t
  rw [List.length_range',List.length_map] at this
  omega

theorem complete {A : Test} (a : Over (interface k) A)
    (q : ∃ z, Agree A z) (m : ∃ n, interface k n ∧ ∀ d, ¬A n d) :
    Allows (Best (price (files k))) A := by
  obtain ⟨z,h⟩ := q
  obtain ⟨n,p,t⟩ := m
  let j := (n-k)/2
  let w := setAt n (!(pattern k n)) z
  unfold interface wall at p
  have b : j<2^k := by unfold j;omega
  have g : Good (w (u k j)) (w (v k j)) := by
    unfold Good w setAt pattern u v j
    split <;> split <;> simp <;> omega
  refine ⟨_,(attain b g).2,?_⟩
  intro i d e
  have y := a i d e
  have u : i≠n := by rintro rfl;exact t d e
  simp [lift,Nat.not_lt.mpr y.1,y.2,w,setAt,u,h _ _ e]

theorem narrow (a : l.length<2^(k+1)) (p : Sub l (demand k)) :
    Allows (Best (price (files k))) (gave l) := by
  obtain ⟨n,m,h⟩ := miss a
  apply complete (k:=k) (fun i d e => (p i d e).1)
  · exact ⟨pattern k,fun i d e => (p i d e).2.symm⟩
  exact ⟨n,m,fun d e => h (List.mem_map.mpr ⟨(n,d),e,rfl⟩)⟩

theorem needed {w : Nat} (h : Width (Best (price (files k))) w) : 2^(k+1)≤w := by
  obtain ⟨l,b,a,t⟩ := h _ (obstruction k)
  exact Nat.le_of_not_gt (fun u => t (narrow (Nat.lt_of_le_of_lt b u) a))

#print axioms needed
end Selector
end CutModel
