import Profiles
namespace Grid
open Envelope

def core : Pt := ⟨2,0,0⟩
def extra (D : Nat) : Pt := ⟨1,D,1⟩

theorem sharp {D : Nat} (h : 2 ≤ D) :
    box D [core] ∧ box D [core,extra D] ∧
    (∀ p q, Small D p q → Same [core] [core,extra D] p q) ∧
    ¬ Same [core] [core,extra D] (D+1) 1 ∧
    (∀ p q, Small D p q → ¬ BestAt [core,extra D] p q (extra D)) ∧
    BestAt [core,extra D] (D+1) 1 (extra D) := by
  have hidden : ∀ p q, Small D p q →
      beats p q core (extra D) ∧ ¬ beats p q (extra D) core := by
    intro p q s
    have i := s.2.1
    have j : D ≤ D*q := by
      have := Nat.mul_le_mul_left D s.1.2
      simpa using this
    simp [beats,Before,cost,core,extra]
    omega
  have win : BestAt [core,extra D] (D+1) 1 (extra D) := by
    simp [BestAt,beats,Before,cost,core,extra]
    omega
  refine ⟨by simp [box,inside,core,h],by simp [box,inside,core,extra,h]; omega,
    ?_,?_,?_,win⟩
  · intro p q s i n
    have f : covers [core] [core,extra D] p q := by
      intro t ht
      simp at ht
      rcases ht with rfl|rfl
      · exact ⟨core,by simp,Or.inr ⟨rfl,Nat.le_refl _⟩⟩
      · exact ⟨core,by simp,(hidden p q s).1⟩
    have g : covers [core,extra D] [core] p q := by
      intro t ht
      simp at ht
      subst t
      exact ⟨core,by simp,Or.inr ⟨rfl,Nat.le_refl _⟩⟩
    exact ⟨move g f,move f g⟩
  · intro e
    obtain ⟨z,b,i,_⟩ := (e 1 _).mpr ⟨_,win,rfl,rfl⟩
    have : z = core := List.mem_singleton.mp b.1
    simp [this,core] at i
  · intro p q s t
    exact (hidden p q s).2 (t.2 core (by simp))

theorem sharpOne :
    (∀ p q, Small 1 p q → Same [⟨1,0,0⟩] [⟨1,0,0⟩,⟨0,1,1⟩] p q) ∧
    ¬ Same [⟨1,0,0⟩] [⟨1,0,0⟩,⟨0,1,1⟩] 2 1 := by
  constructor
  · rintro p q ⟨⟨a,b⟩,c,d⟩ i n
    have : p=1 := by omega
    have : q=1 := by omega
    subst p; subst q
    simp [answer,BestAt,beats,Before,cost]; grind
  · intro eq
    obtain ⟨z,b,i,_⟩ := (eq 1 1).mpr
      ⟨⟨0,1,1⟩,by simp [BestAt,beats,Before,cost],rfl,rfl⟩
    have : z = ⟨1,0,0⟩ := List.mem_singleton.mp b.1
    simp [this] at i

#print axioms sharp
#print axioms sharpOne
end Grid
