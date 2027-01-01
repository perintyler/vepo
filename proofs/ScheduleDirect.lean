import SchedulePack
namespace Shared
namespace Schedule
open Profiles.Linear
variable {X S : Type} {fs gs us vs : List (Feature X)} {f g : Feature X} {k : Nat}

variable {a : Feature S} {bs cs : List (Block X S)}

theorem pull {u : Feature (X × S)}
    (h : Span (fs.map (tensor a) ++ pack bs) u) :
    ∃ f, Span fs f ∧ Span (pack bs) (fun z => u z - tensor a f z) := by
  induction h with
  | zero =>
    refine ⟨_,.zero,?_⟩
    simp only [tensor,Rat.mul_zero,Rat.sub_self]
    exact .zero
  | feature m =>
    rcases List.mem_append.mp m with l|r
    · obtain ⟨f,n,rfl⟩ := List.mem_map.mp l
      refine ⟨_,.feature n,?_⟩
      simp only [Rat.sub_self]
      exact .zero
    refine ⟨_,.zero,?_⟩
    simp only [tensor,Rat.mul_zero,Rat.sub_eq_add_neg,Rat.neg_zero,Rat.add_zero]
    exact .feature r
  | @add u v _ _ l r =>
    obtain ⟨f,b,p⟩ := l
    obtain ⟨g,c,q⟩ := r
    refine ⟨_,.add b c,?_⟩
    have e : (fun z => (u z+v z)-tensor a (fun x => f x+g x) z)=
        (fun z => u z-tensor a f z+(v z-tensor a g z)) := by
      funext z;simp only [tensor];grind
    rw [e];exact .add p q
  | @scale c u _ ih =>
    obtain ⟨f,b,p⟩ := ih
    refine ⟨_,.scale c b,?_⟩
    have e : (fun z => c*u z-tensor a (fun x => c*f x) z)=
        (fun z => c*(u z-tensor a f z)) := by
      funext z;simp only [tensor];grind
    rw [e];exact .scale c p

theorem direct (v : free fs) (h : ¬Span (masks bs) a) (p : free (pack bs)) :
    free (fs.map (tensor a) ++ pack bs) := by
  induction fs with
  | nil => exact p
  | cons f fs ih =>
    refine ⟨fun l => v.1 ?_,ih v.2⟩
    obtain ⟨g,w,z⟩ := pull l
    have e : (fun t => tensor a f t - tensor a g t)=tensor a (fun x => f x-g x) := by
      funext t;simp only [tensor];grind
    rw [e] at z
    have r := collapse z h
    have b : f=g := by
      funext x
      have q : f x-g x=0 := congrFun r x
      grind
    exact b.symm ▸ w

#print axioms direct
end Schedule
end Shared
