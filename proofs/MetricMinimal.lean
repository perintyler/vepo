import MetricRoad
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}

namespace Geometry
open Duel.Data
variable {ids : Word} {T U : Winners.Table}
open Edits
variable {V A C : Winners.Table} {k : Nat} {ds : List Cell}
namespace Width
variable {m r : Nat}

def Lost (ids : Word) (B : Nat) (T U : Winners.Table) (i k : Nat) :=
  i∈ids ∧ k<B ∧ (T i k).isSome=true ∧ U i k=none

theorem strictRank (h : Metric ids B T) (a : i∈ids) (b : j∈ids)
    (p : T i j=some d) (s : ¬(T j i).isSome=true) :
    rank ids T j < rank ids T i := by
  have g (x) (q : x∈ids) (r : (T j x).isSome=true) : (T i x).isSome=true := by
    obtain ⟨_,t⟩ := Option.isSome_iff_exists.mp r
    obtain ⟨_,f,_⟩ := h.tri _ a _ b _ (h.inside x q) _ _ p t
    exact Option.isSome_iff_exists.mpr ⟨_,f⟩
  have eq : (ids.filter fun x => (T i x).isSome).filter (fun x => (T j x).isSome) =
      ids.filter (fun x => (T j x).isSome) := by
    rw [List.filter_filter]
    apply List.filter_congr
    intro x m
    apply Bool.eq_iff_iff.mpr
    simpa using (and_iff_right_of_imp (g x m))
  unfold rank
  rw [← eq]
  refine List.length_filter_lt_length_iff_exists.mpr ⟨i,?_,?_⟩
  · simp [a,h.self i a]
  exact s


theorem via (h : Metric ids B T) (a : i∈ids) (b : j∈ids) (z : k<B)
    (p : (T i j).isSome=true) (v : (T j k).isSome=true) : (T i k).isSome=true := by
  obtain ⟨_,e⟩ := Option.isSome_iff_exists.mp p
  obtain ⟨_,g⟩ := Option.isSome_iff_exists.mp v
  obtain ⟨_,r,_⟩ := h.tri _ a _ b _ z _ _ e g
  exact Option.isSome_iff_exists.mpr ⟨_,r⟩

theorem alsoLost (h : Metric ids B T) (g : Metric ids B U) (p : Held ids T U)
    (s : Lost ids B T U i k) (r : (x,c)∈block ids T i k) : Lost ids B T U x c := by
  obtain ⟨a,b,d,rfl⟩ := member.mp r
  obtain ⟨v,z,u,w⟩ := s
  refine ⟨a,z,via h a v z d u,?_⟩
  rw [p i v x a] at b
  cases e : U x c with
  | none => rfl
  | some n =>
    have t := via g v a z b (by simp [e])
    simp [w] at t

def Minimal (ids : Word) (B : Nat) (T U : Winners.Table) (i k : Nat) :=
  Lost ids B T U i k ∧ ∀ j∈ids, (T i j).isSome=true → (T j k).isSome=true →
    (T j i).isSome=true

theorem minimal (h : Metric ids B T) (g : Metric ids B U) (p : Held ids T U)
    (s : ∃ i k, Lost ids B T U i k) : ∃ i k, Minimal ids B T U i k := by
  obtain ⟨x,c,w⟩ := s
  obtain ⟨_,⟨i,k,t,rfl⟩,l⟩ := least
    (p:=fun r => ∃ i k, Lost ids B T U i k ∧ rank ids T i=r) ⟨_,x,c,w,rfl⟩
  refine ⟨i,k,t,?_⟩
  intro j q a b
  obtain ⟨v,z,_,u⟩ := t
  have e : U j k=none := by
    cases r : U j k with
    | none => rfl
    | some n =>
      have y := via g v q z (by rwa [← p i v j q]) (by simp [r])
      simp [u] at y
  have f := l _ ⟨j,k,⟨q,z,b,e⟩,rfl⟩
  obtain ⟨_,m⟩ := Option.isSome_iff_exists.mp a
  exact Classical.byContradiction fun bad => Nat.not_lt_of_ge f (strictRank h v q m bad)

#print axioms minimal
end Width
end Geometry
end Rewire
end Envelope
