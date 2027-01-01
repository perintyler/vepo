import LeastWidth
namespace Envelope
namespace HistoryLeast
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver

def eligible (k : Nat) (T S : List Word) :=
  (gaps T S).filter fun v => decide (width v≤k)

def shortest (k : Nat) (T S : List Word) := (eligible k T S).minOn? List.length

def Attains (Q P : Policy) (k n : Nat) :=
  ∃ v, Miss Q P v ∧ width v≤k ∧ v.length≤n

theorem eligibleLaw : v∈eligible k T S ↔ v∈gaps T S ∧ width v≤k := by
  simp [eligible]

theorem withinLaw : shortest k T S=none ↔ Within k (listed T) (listed S) := by
  rw [shortest,noMin,bySize]
  constructor
  · intro h v m
    apply Nat.lt_of_not_ge
    intro l
    obtain ⟨p,e,_⟩ := found m
    exact h _ (eligibleLaw.mpr ⟨p,by rwa [e]⟩)
  intro h v p
  obtain ⟨b,l⟩ := eligibleLaw.mp p
  exact Nat.not_le_of_lt (h v (gapLaw.mp b).2) l

theorem leastLength (p : shortest k T S=some v) :
    Miss (listed T) (listed S) v ∧ width v≤k ∧
    ∀ n, Attains (listed T) (listed S) k n ↔ v.length≤n := by
  obtain ⟨t,a⟩ := eligibleLaw.mp (List.minOn?_mem p)
  have g := (gapLaw.mp t).2
  refine ⟨g,a,fun n => ⟨?_,fun b => ⟨_,g,a,b⟩⟩⟩
  rintro ⟨w,q,l,b⟩
  obtain ⟨h,e,r⟩ := found q
  have s := minBound p (eligibleLaw.mpr ⟨h,by rwa [e]⟩)
  exact Nat.le_trans s (by rwa [r])

def enough (k n : Nat) (T S : List Word) :=
  (shortest k T S).any fun v => decide (v.length≤n)

theorem region : enough k n T S=true ↔ Attains (listed T) (listed S) k n := by
  unfold enough
  cases h : shortest k T S with
  | none =>
    have b := bySize.mp (withinLaw.mp h)
    refine ⟨by simp,?_⟩
    rintro ⟨u,p,t,_⟩
    exact (Nat.not_le_of_lt (b u p) t).elim
  | some v =>
    rw [(leastLength h).2.2 n]
    simp

#print axioms withinLaw
#print axioms leastLength
#print axioms region
end HistoryLeast
end Envelope
