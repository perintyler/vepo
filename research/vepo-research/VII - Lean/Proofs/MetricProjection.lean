import MetricRows
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}

namespace Geometry
open Duel.Data
variable {ids : Word} {T U : Winners.Table}

abbrev model (ids : Word) (B L : Nat) (T : Winners.Table) :=
  Spine (visible ids) (Data ids B T) B L

theorem projectEdge (h : Metric ids B T) (p : model ids B L T i j) :
    ∃ d, Link ids B T (i%B) (j%B) d ∧ 1+i/B=d+j/B ∧
    (i%B=j%B → d=0) := by
  cases p with
  | @next x a v _ =>
    have b := h.inside x v
    rw [(slotLaw b a).1,(slotLaw b a).2,(slotLaw b (a+1)).1,(slotLaw b (a+1)).2]
    exact ⟨0,.inl rfl,by omega,fun _ => rfl⟩
  | @exit x a y v =>
    obtain ⟨m,b,q⟩ := v
    have r := h.inside x m
    rw [(slotLaw r a).1,(slotLaw r a).2,Nat.mod_eq_of_lt b,Nat.div_eq_of_lt b]
    refine ⟨a+1,.inr ⟨_,Nat.le_refl _,m,b,q⟩,by omega,?_⟩
    rintro rfl
    rw [h.self _ m] at q
    exact (Option.some.inj q).symm

theorem projectRoute (h : Metric ids B T) (p : Route (model ids B L T) i j n) :
    ∃ d, Link ids B T (i%B) (j%B) d ∧ n+i/B=d+j/B ∧
    (Anti ids T → i%B=j%B → d=0) := by
  induction p with
  | self => exact ⟨0,.inl rfl,rfl,fun _ _ => rfl⟩
  | @step x y j n e _ ih =>
    obtain ⟨a,s,u,l⟩ := projectEdge h e
    obtain ⟨b,t,v,m⟩ := ih
    refine ⟨_,compose h s t,by omega,?_⟩
    intro r z
    have g := antisymm r s (show Link ids B T (y%B) (x%B) b from z.symm ▸ t)
    rw [l g,m r (g.symm.trans z)]

theorem acyclic (h : Metric ids B T) (g : Anti ids T) : DAG (model ids B L T) := by
  intro i d p
  obtain ⟨_,_,e,z⟩ := projectRoute h p
  have := z g rfl
  omega

theorem lower (h : Metric ids B T) (a : i∈ids) (p : Route (model ids B L T) i j n) :
    ∃ d, T i (j%B)=some d ∧ d≤n := by
  obtain ⟨d,v,r,_⟩ := projectRoute h p
  rw [Nat.mod_eq_of_lt (h.inside i a)] at v
  rw [Nat.div_eq_of_lt (h.inside i a)] at r
  have := Nat.zero_le (j/B)
  rcases v with e|⟨k,b,_,_,s⟩
  · exact ⟨0,by rw [← e,h.self i a],Nat.zero_le _⟩
  exact ⟨_,s,by omega⟩

#print axioms acyclic
#print axioms lower
end Geometry
end Rewire
end Envelope
