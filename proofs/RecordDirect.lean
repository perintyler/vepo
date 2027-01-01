import RecordScreen
namespace CutModel
namespace Parity
open Records

def render (ts : List Factor) (ks : List Pair) :=
  ks.flatMap fun p => term p.1 p.2 (weight ts p / 2)

def priceOffset (ts : List Factor) (ks : List Pair) :=
  (ks.map fun p => shift (weight ts p / 2)).sum

def Real (f : Energy) := ∃ ds c, ∀ x, Records.total ds x=c+f x

def create (fs : List File) : Option (List Doc × Int) :=
  let ts := factors fs
  let ks := basis ts
  if ks.all (fun p => weight ts p%2==0) then
    some (render ts ks,priceOffset ts ks - price fs Flow.probe)
  else none

theorem make (ts : List Factor) (ks : List Pair) (h : ∀ p∈ks, weight ts p%2=0) (x : Bits) :
    Records.total (render ts ks) x=priceOffset ts ks+evalPairs ks (monomial ts) x := by
  induction ks with
  | nil => simp [render,Records.total,Records.read,price,priceOffset,evalPairs]
  | cons p ks ih =>
    have e := h p (by simp)
    specialize ih (fun q m => h q (by simp [m]))
    unfold render priceOffset at *
    rw [List.flatMap_cons,Records.append,weighted,ih,List.map_cons,List.sum_cons,evalPairs]
    simp only [prod,monomial]
    split <;> simp <;> omega

theorem creation (fs : List File) :
    (create fs).isSome=true ↔ Even (factors fs) := by
  unfold create
  simp only [List.all_eq_true,beq_iff_eq]
  split <;> simp_all [Even]

theorem exactCost {fs : List File} {ds : List Doc} {c : Int} (h : create fs=some (ds,c))
    (x : Bits) : Records.total ds x=c+price fs x := by
  unfold create at h
  simp only [List.all_eq_true,beq_iff_eq] at h
  split at h
  · rename_i e
    cases h
    rw [make _ _ e,factorLaw fs x]
    omega
  contradiction

theorem necessary {f : Energy} (h : Real f) : Flat f := by
  obtain ⟨ds,c,m⟩ := h
  intro x
  have a := noOdd ds x Flow.probe
  rw [m,m] at a
  omega

theorem suffice {fs : List File} (h : Even (factors fs)) : Real (price fs) := by
  obtain ⟨⟨ds,c⟩,m⟩ := Option.isSome_iff_exists.mp ((creation fs).mpr h)
  exact ⟨ds,c,exactCost m⟩

theorem criterion (fs : List File) :
    (Real (price fs) ↔ Flat (price fs)) ∧
    (Real (price fs) ↔ Screen (price fs)) ∧
    (Real (price fs) ↔ (create fs).isSome=true) := by
  have a : Flat (price fs) → Screen (price fs) :=
    fun h => ⟨fun _ => h _,fun _ _ _ => h _⟩
  rw [creation]
  exact ⟨⟨necessary,fun h => suffice (screen (a h))⟩,⟨fun h => a (necessary h),fun h => suffice (screen h)⟩,
    ⟨fun h => screen (a (necessary h)),suffice⟩⟩

#print axioms exactCost
#print axioms criterion
end Parity
end CutModel
