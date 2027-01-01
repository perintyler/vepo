import SolverPrune
namespace Envelope
namespace HistorySolver
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistoryAdd

theorem basis (g : Good S T) (m : Part S Mixed) (e : Equivalent (listed S) P) :
    Basis P T := by
  apply HistoryBasis.sufficient
  · have h : Implies (listed T) (listed S) :=
      unitLaw.mpr (rawLaw.mpr fun _ p _ => g.all _ p)
    exact ⟨compose h e.1,compose e.2 (includeAll fun _ p => g.part p)⟩
  intro v p
  refine ⟨m _ (g.part p),?_⟩
  intro u q r
  have a := g.apart _ (List.mem_of_mem_erase q) _ p r
  subst u
  exact g.nodup.not_mem_erase q

def tests (k : Nat) (S : List Word) := prune (project k S)
def price (k : Nat) (S : List Word) := (tests k S).length

theorem listLaw (k : Nat) (S : List Word) :
    Part (tests k S) (Targets k (listed S)) ∧ Basis (Targets k (listed S)) (tests k S) := by
  have m : Part (project k S) Mixed := fun _ p => (member p).1
  exact ⟨fun _ p => member ((pruned m).part p),basis (pruned m) m (same _ _)⟩

def accept (k : Nat) (T S : List Word) :=
  (tests k S).all fun v => T.any fun u => supplies u v

theorem acceptLaw : accept k T S=true ↔ Within k (listed T) (listed S) := by
  have b := listLaw k S
  have h : Within k (listed T) (listed S) ↔ Implies (listed T) (listed (tests k S)) := by
    rw [exactLaw,← capTarget]
    exact ⟨fun r => compose r b.2.same.2,fun r => compose r b.2.same.1⟩
  rw [accept,List.all_eq_true,h,Implies,unitLaw,rawLaw]
  constructor
  · intro r v t m
    obtain ⟨u,p,z⟩ := List.any_eq_true.mp (r v t)
    exact ⟨u,p,(suppliesLaw m).mp z⟩
  intro r v p
  have m := (b.1 v p).1
  obtain ⟨u,t,z⟩ := r v p m
  exact List.any_eq_true.mpr ⟨u,t,(suppliesLaw m).mpr z⟩

#print axioms basis
#print axioms listLaw
#print axioms acceptLaw
end HistorySolver
end Envelope
