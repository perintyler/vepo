import LimitedRival
namespace Envelope
namespace ForkLimited
open RankedFork AuditWalk ForkClass ForkHorizon
variable {ids w hs : Word} {es : Edges} {a b x y z c d i B h k m n : Nat} {tests : List Word}

def depth (i h k y : Nat) :=
  if h=1 ∨ k=2 then 0 else if h=2 ∨ i≤y then 1 else 2

def Need (i h k x y : Nat) (w : Word) :=
  Occupy w x y ∧ ¬Before w.length i ((depth i h k y+1)*w.count x) y ∧
  w.length=w.count x+w.count y

theorem fits (g : Setup ids x y i B) (l : 1≤h) :
    Fits ids (exampleGraph ids x y i B (depth i h k y) false) i h := by
  refine ⟨acyclic g,_,?_,cover g⟩
  rw [List.length_range']
  unfold depth
  split
  · omega
  split <;> omega

theorem demand (g : Setup ids x y i B) (l : 1≤h) (t : 2≤k)
    (s : Certifies ids B i h k tests) :
    ∃ w∈tests, Need i h k x y w := by
  apply Classical.byContradiction
  intro d
  have a := s.2 _ (fits (k:=k) g l) (fun w p => by
    obtain ⟨o,r,_⟩ := s.1 w p
    exact Classical.byContradiction fun e => d ⟨w,p,rival g g.lt ⟨o,r,e⟩⟩)
  have f := (ForkHorizon.threshold g g.lt t).mp a
  simp only [jump,depth,Bool.toNat_false,Nat.add_zero] at f
  grind

theorem sharedOnly (t : 2≤k) (l : 1≤h) (a : Need i h k x y w)
    (b : Need i h k y x w) : span i h k x y=2 := by
  have q := List.count_pos_iff.mpr a.1.1
  have p := List.count_pos_iff.mpr b.1.1
  obtain ⟨_,f,e⟩ := a
  obtain ⟨_,g,_⟩ := b
  unfold span short
  simp only [Bool.and_eq_true,decide_eq_true_eq]
  unfold depth Before at f g
  split
  · rfl
  split at f <;> split at g <;> try omega
  all_goals split at f <;> split at g <;> omega

#print axioms demand
#print axioms sharedOnly
end ForkLimited
end Envelope
