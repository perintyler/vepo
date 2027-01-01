import DuelReach
namespace Envelope
namespace Attached
open Prune Leaves
variable {I : Nat → Prop} {H G : Row} {B s a x y c n k m T : Nat} {w : Word} {E : Extension}

def wired (I : Nat → Prop) (B s a : Nat) : Extension where
  fresh z := (B≤z ∧ z<B+s) ∨ (probe I (B+s) s a).fresh z
  parents z := if z≤B+s then [if z=B then a else z-1] else (probe I (B+s) s a).parents z

def Live (E : Extension) := ∀ x, E.fresh x → E.parents x≠[]

theorem raiseBound (h : Bound I H B) (u : B≤T) : Bound I H T :=
  ⟨fun _ i => Nat.lt_of_lt_of_le (h.visible _ i) u,
    fun _ _ _ p => ⟨(h.row _ _ _ p).1,Nat.lt_of_lt_of_le (h.row _ _ _ p).2 u⟩⟩

theorem interval (l : B≤x) (r : x≤B+s) : (wired I B s a).fresh x := by
  rcases Nat.eq_or_lt_of_le r with h|h
  · exact Or.inr (Or.inl (by omega))
  exact Or.inl ⟨l,h⟩

theorem late : Late B (wired I B s a) := by
  rintro z (h|p)
  · exact h.1
  have := high p;omega

theorem legal (h : Bound I H B) (ia : I a) : Legal I (wired I B s a) := by
  obtain ⟨⟨t,u⟩,rank,r⟩ := lawful (s:=s) (raiseBound h (Nat.le_add_right B s)) ia
  refine ⟨⟨t+B+s,?_⟩,fun x => if x≤B+s then x else rank x+(B+s+1),?_⟩
  · rintro x (v|v)
    · omega
    have := u x v;omega
  intro x v y m
  have b := late x v
  by_cases e : x≤B+s
  · simp only [wired,ite_eq_left e,List.mem_singleton] at m
    split at m
    · exact Or.inl (m.symm ▸ ia)
    exact Or.inr ⟨interval (by omega) (by omega),by simp [e,show y≤B+s by omega];omega⟩
  have f := v.resolve_left (by omega)
  simp only [wired,ite_eq_right e] at m
  rcases r x f y m with l|⟨z,i⟩
  · exact Or.inl l
  exact Or.inr ⟨Or.inr z,by simp only [ite_eq_right e];split <;> omega⟩

theorem narrow : Narrow (wired I B s a) 2 := by
  intro x t
  simp only [wired,probe]
  grind

theorem live : Live (wired I B s a) := by
  intro x t
  simp only [wired,probe]
  grind

#print axioms legal
end Attached
end Envelope
