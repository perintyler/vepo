import StairPivot
namespace Staircase
variable {X Y : Type} {xs : List X} {ys : List Y} {a : X → Nat} {b : Y → Nat}
variable {x : X} {y : Y} {k j d : Nat}

theorem remove [DecidableEq X] [DecidableEq Y]
    (p : fits a b xs ys d (k+1)) (l : x∈xs) (r : y∈ys)
    (h : k<rows a xs (a x+1)) : fits a b (xs.erase x) (ys.erase y) d k := by
  intro j m
  have g := p j m
  have u : rows a xs j=rows a (xs.erase x) j+(if a x<j then 1 else 0) := by
    unfold rows
    rw [(List.perm_cons_erase l).countP_eq,List.countP_cons]
    simp
  by_cases q : a x<j
  · rw [ite_eq_left q] at u
    have := grows a xs (i:=a x+1) q
    omega
  have v : cols b ys d j=cols b (ys.erase y) d j+(if j+b y≤d then 1 else 0) := by
    unfold cols
    rw [(List.perm_cons_erase r).countP_eq,List.countP_cons]
    simp
  rw [ite_eq_right q] at u
  split at v <;> omega

def matching (a : X → Nat) (b : Y → Nat) (xs : List X) (ys : List Y) (d : Nat)
    (ps : List (X × Y)) :=
  (ps.map Prod.fst).Nodup ∧ (ps.map Prod.snd).Nodup ∧
    ∀ p∈ps, p.1∈xs ∧ p.2∈ys ∧ a p.1+b p.2≤d

theorem pairUp (u : xs.Nodup) (v : ys.Nodup) (p : fits a b xs ys d k) :
    ∃ ps, matching a b xs ys d ps ∧ ps.length=k := by
  classical
  induction k generalizing xs ys with
  | zero => exact ⟨[],by simp [matching]⟩
  | succ k ih =>
    obtain ⟨x,m,y,n,c,f⟩ := choose p
    obtain ⟨ps,⟨l,r,g⟩,e⟩ := ih (u.erase _) (v.erase _) (remove p m n f)
    refine ⟨(x,y)::ps,⟨List.nodup_cons.mpr ⟨?_,l⟩,List.nodup_cons.mpr ⟨?_,r⟩,?_⟩,
      by rw [List.length_cons,e]⟩
    · intro h
      obtain ⟨t,b,q⟩ := List.mem_map.mp h
      change t.1=x at q
      subst x
      exact u.not_mem_erase (g t b).1
    · intro h
      obtain ⟨t,b,q⟩ := List.mem_map.mp h
      change t.2=y at q
      subst y
      exact v.not_mem_erase (g t b).2.1
    intro t h
    rcases List.mem_cons.mp h with rfl|z
    · exact ⟨m,n,c⟩
    obtain ⟨i,j,w⟩ := g t z
    exact ⟨List.erase_subset i,List.erase_subset j,w⟩

#print axioms pairUp
end Staircase
