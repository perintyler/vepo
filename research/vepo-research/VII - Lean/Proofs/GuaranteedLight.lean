import GuaranteedDecoder
namespace Envelope
namespace Guaranteed
open FixedLoss PairOracle
variable {Q R : Type} {m a b i j n k : Nat} {ps : List Pair} {xs : Word}

def touched (i : Nat) (p : Pair) := i=p.1 ∨ i=p.2
instance (i p) : Decidable (touched i p) := by unfold touched;infer_instance

theorem meeting (ps : List Pair) (m i j : Nat) :
    gap (oracle m i) (oracle m j) ps +
      (if ∃ p ∈ ps, touched i p ∧ touched j p then 1 else 0)
      ≤ hits i ps + hits j ps := by
  induction ps with
  | nil => simp [gap,hits]
  | cons p ps ih =>
    obtain ⟨x,y⟩ := p
    have t : ¬touched i (x,y) → ¬touched j (x,y) → oracle m i (x,y)=oracle m j (x,y) := by
      simp [touched,oracle,bit]
      grind
    have e : (∃ p ∈ (x,y)::ps, touched i p ∧ touched j p) ↔
        touched i (x,y) ∧ touched j (x,y) ∨ ∃ p ∈ ps, touched i p ∧ touched j p := by
      simp only [List.mem_cons];grind
    simp only [hits,gap,e]
    simp only [touched] at *
    grind

theorem alone (h : Separated m (oracle m) ps) {p : Pair} (r : p ∈ ps)
    (u : Scalar.privateID m i) (v : Scalar.privateID m j)
    (x : hits i ps=1) (y : hits j ps=1) (a : touched i p) (b : touched j p) : i=j := by
  apply Classical.byContradiction
  intro e
  have := h _ u _ v e
  have z := meeting ps m i j
  rw [ite_eq_left (show ∃ p ∈ ps, touched i p ∧ touched j p from ⟨p,r,a,b⟩)] at z
  omega

theorem found (h : hits i ps=1) : ∃ p ∈ ps, touched i p := by
  induction ps with
  | nil => simp [hits] at h
  | cons p ps ih =>
    obtain ⟨x,y⟩ := p
    rw [hits] at h
    by_cases e : i=x ∨ i=y
    · exact ⟨_,List.mem_cons_self,e⟩
    obtain ⟨q,r,v⟩ := ih (by rw [ite_eq_right e] at h;omega)
    exact ⟨q,List.mem_cons_of_mem _ r,v⟩

def light (m : Nat) (ps : List Pair) :=
  (PrivateQuery.labels m).filter (fun i => hits i ps == 1)

open Classical in
noncomputable def owner (m : Nat) (ps : List Pair) (p : Pair) :=
  if z : ∃ i ∈ light m ps, touched i p then z.choose else 0

theorem small (h : Separated m (oracle m) ps) : (light m ps).length ≤ ps.length := by
  have u (x) : x ∈ light m ps ↔ Scalar.privateID m x ∧ hits x ps=1 := by
    simp [light,Scalar.privateID,PrivateQuery.listed]
  have t : light m ps ⊆ ps.map (owner m ps) := by
    intro x v
    obtain ⟨l,y⟩ := (u x).mp v
    obtain ⟨p,r,b⟩ := found y
    have z : ∃ i ∈ light m ps, touched i p := ⟨x,v,b⟩
    obtain ⟨f,g⟩ := z.choose_spec
    obtain ⟨d,w⟩ := (u _).mp f
    exact List.mem_map.mpr ⟨p,r,by rw [owner,dite_eq_left z];exact alone h r d l w y g b⟩
  have d : (light m ps).Nodup := List.Nodup.sublist List.filter_sublist List.nodup_range'
  simpa using d.length_le_of_subset t

#print axioms small
end Guaranteed
end Envelope
