import BeliefPossible
namespace Cache
namespace Belief
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal Cache.Preview
variable {X K E : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {d n : Nat} {k : K} {r s : List (Event K E)} {q : List (Event X E)}
  {L : List (Event X E) → Prop} {u : Strategy K E}

def Serves (L : List (Event X E) → Prop) (f : X → K) (d : Nat)
    (dst : Cap K) (u : Strategy K E) :=
  (∀ t, L t → atCut d f u [] t=[]) ∧
  (∀ q t, L (q++t) → Fits dst (atCut d f u q t)) ∧
  ∀ q e t, L (q++e::t) →
    Hit (atCut d f u q (e::t)) (Cache.encode f e) ∧
    Allowed (atCut d f u q (e::t)) (Cache.encode f e) (atCut d f u (q++[e]) t)

theorem follow (b : Serves L f d dst u) (v : L (q++t)) :
    Plan dst (atCut d f u q t) (t.map (Cache.encode f)) := by
  induction t generalizing q with
  | nil => exact .stop
  | cons e t ih =>
    obtain ⟨h,a⟩ := b.2.2 _ _ _ v
    rw [← List.singleton_append,← List.append_assoc] at v
    exact .step h a (b.2.1 _ _ v) (ih v)

theorem mandatory (a : Feasible src L) (b : Serves L f d dst u) :
    reserve L f d r s ⊆ u r s := by
  intro y m
  obtain ⟨t,⟨h,v,w⟩,o,g⟩ := (Belief.mem a).mp m
  obtain ⟨p,q,rfl,rfl,rfl⟩ := Belief.split w
  subst s
  exact Preview.needed g (follow b v)

theorem back {e : Event K E} {s' : List (Event K E)}
    (h : Possible L f d (r++[e]) (s'.take d) k) :
    Possible L f d r ((e::s').take d) k ∨ e.1=.ok k := by
  obtain ⟨t,⟨a,b,c⟩,v,g⟩ := h
  rcases Preview.before (e:=e) g with z|z
  · left
    refine ⟨e::t,⟨a,b,by simpa using c⟩,?_,z⟩
    cases d with
    | zero => simp
    | succ d =>
      have i := congrArg (List.take d) v
      simp [List.take_take] at i
      simp [i]
  exact .inr z

#print axioms follow
#print axioms mandatory
#print axioms back
end Belief
end Cache
