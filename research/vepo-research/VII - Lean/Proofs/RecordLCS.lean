import RecordDirect
namespace CutModel
namespace Alignment
open Records

abbrev Letter := Option Nat
abbrev Scores := Word → Nat

def push (c : Letter) (f : Scores) : Scores
  | [] => 0
  | t::ts => max (f (t::ts)) (max (push c f ts) (if c=t then f ts+1 else 0))

def score : Word → Scores
  | [] => fun _ => 0
  | c::cs => push c (score cs)

def Both (u v z : Word) := z.Sublist u ∧ z.Sublist v

theorem bound (u v z : Word) (p : Both u v z) : z.length≤score u v := by
  induction u generalizing v z with
  | nil => simp [Both] at p; simp [p]
  | cons c cs ih =>
    rw [score]
    induction v generalizing z with
    | nil => simp [Both] at p;simp [p]
    | cons d ds sub =>
      rw [push]
      obtain ⟨a,b⟩ := p
      rcases List.sublist_cons_iff.mp a with r|⟨w,rfl,r⟩
      · exact Nat.le_trans (ih _ _ ⟨r,b⟩) (Nat.le_max_left ..)
      rcases List.sublist_cons_iff.mp b with t|⟨q,e,t⟩
      · have := sub _ ⟨a,t⟩
        omega
      cases e
      have := ih _ _ ⟨r,t⟩
      simp only [List.length_cons,ite_true]
      omega

theorem achieve (u v : Word) : ∃ z, Both u v z ∧ z.length=score u v := by
  induction u generalizing v with
  | nil => exact ⟨[],⟨List.nil_sublist _,List.nil_sublist _⟩,rfl⟩
  | cons c cs ih =>
    rw [score]
    induction v with
    | nil => exact ⟨[],⟨List.nil_sublist _,List.nil_sublist _⟩,rfl⟩
    | cons d ds sub =>
      rw [push]
      obtain ⟨x,⟨a,b⟩,e⟩ := ih (d::ds)
      obtain ⟨y,⟨g,h⟩,r⟩ := sub
      by_cases t : score cs (d::ds)≥max (push c (score cs) ds) (if c=d then score cs ds+1 else 0)
      · exact ⟨x,⟨a.cons _,b⟩,by rw [Nat.max_eq_left t,e]⟩
      by_cases l : c=d
      · subst d
        obtain ⟨z,⟨p,q⟩,w⟩ := ih ds
        by_cases m : score cs ds+1≤push c (score cs) ds
        · exact ⟨y,⟨g,h.cons _⟩,by simp only [ite_true] at *;omega⟩
        exact ⟨c::z,⟨p.cons_cons _,q.cons_cons _⟩,by simp only [ite_true,List.length_cons] at *;omega⟩
      exact ⟨y,⟨g,h.cons _⟩,by simp only [l,ite_false] at *;omega⟩

#print axioms bound
#print axioms achieve
end Alignment
end CutModel
