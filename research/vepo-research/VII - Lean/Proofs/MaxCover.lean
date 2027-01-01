import MaxClass
namespace Envelope
namespace MaxKey
open Arms Copies

def Above (H : Row) (x y : Nat) := x ≠ y ∧ Reach H x y

def Strict (H : Row) (I : Nat → Prop) :=
  ∀ x y z, I x → I y → I z → Above H x y → Above H y z → Above H x z

variable {H : Row} {I : Nat → Prop} {w u : Word} {x y : Nat}

theorem peak (s : Strict H I) (o : Over I w) (ne : w ≠ []) :
    ∃ x ∈ w, ∀ z ∈ w, ¬ Above H z x := by
  induction w with
  | nil => contradiction
  | cons x w ih =>
    by_cases e : w=[]
    · subst w
      exact ⟨x,by simp,by simp [Above]⟩
    obtain ⟨y,m,t⟩ := ih (fun _ h => o _ (List.mem_cons_of_mem _ h)) e
    by_cases h : Above H x y
    · refine ⟨x,by simp,?_⟩
      intro z a r
      rcases List.mem_cons.mp a with rfl|g
      · exact r.1 rfl
      exact t _ g (s z x y (o _ (List.mem_cons_of_mem _ g)) (o _ (by simp))
        (o _ (List.mem_cons_of_mem _ m)) r h)
    refine ⟨y,List.mem_cons_of_mem _ m,?_⟩
    intro z a
    rcases List.mem_cons.mp a with rfl|g
    · exact h
    exact t z g

theorem covers (s : Strict H I) (u : Word) : Covers H I u := by
  classical
  rintro w ⟨o,rfl⟩ y a
  refine ⟨o y a,?_,?_⟩
  · let v := w.filter fun z => decide (z=y ∨ Above H z y)
    have m : y ∈ v := List.mem_filter.mpr ⟨a,decide_eq_true (.inl rfl)⟩
    have sub : v ⊆ w := List.filter_sublist.subset
    obtain ⟨x,b,t⟩ := peak s (w:=v) (fun _ h => o _ (sub h)) (by intro e;rw [e] at m;contradiction)
    have e : x=y ∨ Above H x y := of_decide_eq_true (List.mem_filter.mp b).2
    have h : x ∈ maxima H w := by
      refine List.mem_filter.mpr ⟨List.mem_eraseDups.mpr (sub b),decide_eq_true ?_⟩
      intro z i ne r
      have q : Above H z x := ⟨ne,r⟩
      have j : Above H z y := e.elim (fun eq => eq ▸ q)
        (s z x y (o _ i) (o _ (sub b)) (o _ a) q)
      exact t z (List.mem_filter.mpr ⟨i,decide_eq_true (.inr j)⟩) q
    exact e.elim (fun eq => .inl (eq ▸ h)) (fun r => .inr ⟨x,h,r⟩)
  intro x h ne
  exact of_decide_eq_true (List.mem_filter.mp h).2 y a ne

theorem internal (o : Over I u) (f : Free H u) (a : y ∈ u) : Admits H I u y :=
  ⟨o _ a,.inl a,fun x h => f.2 x h y a⟩

theorem ancestor (s : Strict H I) (o : Over I u) (f : Free H u)
    (a : x ∈ u) (g : I y) (r : Reach H x y) : Admits H I u y := by
  by_cases e : x=y
  · exact internal o f (e ▸ a)
  refine ⟨g,.inr ⟨x,a,e,r⟩,?_⟩
  intro z m ne t
  have h := s x y z (o _ a) g (o _ m) ⟨e,r⟩ ⟨ne,t⟩
  exact f.2 z m x a h.1 h.2

#print axioms covers
#print axioms ancestor
end MaxKey
end Envelope
