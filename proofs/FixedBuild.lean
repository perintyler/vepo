import FixedEnable
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}

namespace Geometry
open Duel.Data
variable {ids : Word} {T U : Winners.Table}
namespace Fixed
variable {k : Nat}
variable {z : Nat}

def build (ids : Word) (B : Nat) (T : Winners.Table) (x : Nat) : Word :=
  (List.range B).filter fun y =>
    can ids B T x y && (List.range B).any fun t =>
      ready ids B T t x && !(ready ids B T t y)

abbrev built (ids : Word) (B : Nat) (T : Winners.Table) := Planner.arcs (build ids B T)

theorem builtLaw : built ids B T x y ↔ Allowed ids B T x y ∧
    ∃ t<B, ready ids B T t x=true ∧ ready ids B T t y=false := by
  simp [built,Planner.arcs,build,canLaw,Allowed];grind

theorem routeOrder (s : Route (built ids B T) x y n)
    (a : ready ids B T k y=true) : ∃ t, ready ids B T t x=true ∧ t+n≤k := by
  induction s generalizing k with
  | self => exact ⟨_,a,by omega⟩
  | step e _ ih =>
    obtain ⟨t,q,l⟩ := ih a
    obtain ⟨_,r,_,p,v⟩ := builtLaw.mp e
    have g : r<t := by
      by_cases u : t≤r
      · have := later q u
        simp [v] at this
      omega
    exact ⟨r,p,by omega⟩

theorem supply (m : Metric ids B T) (h : ∀ j<B, ready ids B T B j=true) :
    Real ids B T (built ids B T) ∧ DAG (built ids B T) := by
  constructor
  · refine sufficientRule ⟨m.inside,m.self,m.zero,fun _ _ e => (builtLaw.mp e).1,?_⟩
    intro i p j z d t
    obtain ⟨n,u,l⟩ := least (p:=fun k => ready ids B T k j=true) ⟨B,h j z⟩
    cases n with
    | zero => simp [ready] at u
    | succ n =>
      obtain ⟨x,v,q,w⟩ := (readyLaw.mp u).2 i p d t
      refine ⟨x,q,builtLaw.mpr ⟨w,n,l B (h j z),v,?_⟩⟩
      exact Bool.eq_false_iff.mpr fun g => Nat.not_succ_le_self _ (l _ g)
  intro i n r
  cases n with
  | zero => rfl
  | succ n =>
    have a : i<B := by
      cases r with
      | step e _ => exact (builtLaw.mp e).1.1
    obtain ⟨_,u,l⟩ := least (p:=fun k => ready ids B T k i=true) ⟨B,h i a⟩
    obtain ⟨k,v,t⟩ := routeOrder r u
    have := l k v
    omega

def accepts (ids : Word) (B : Nat) (T : Winners.Table) :=
  Width.valid ids B T && (List.range B).all (ready ids B T B)

theorem acceptsLaw : accepts ids B T=true ↔ ∃ E, Real ids B T E ∧ DAG E := by
  simp only [accepts,Bool.and_eq_true,Width.validLaw,List.all_eq_true,List.mem_range]
  constructor
  · rintro ⟨v,p⟩
    exact ⟨_,supply v p⟩
  rintro ⟨E,h,g⟩
  refine ⟨necessary h.1.1 h.2,fun j z => enabled h g z ?_⟩
  unfold height
  exact Nat.le_trans List.filter_sublist.length_le (by simp)

#print axioms supply
#print axioms acceptsLaw
end Fixed
end Geometry
end Rewire
end Envelope
