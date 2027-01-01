import TripleEdges
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

namespace PairwiseCost
open Unary Alternating
variable {vs : List Nat} {f : Energy} {i j : Nat} {x y : Bits} {ss : List Site}

variable {D : SetList} {v s : Bits}

namespace Triples
variable {k n : Nat} {us : List Nat} {g : Energy}

variable {es : Graph} {A B e : SetList}

def missing (es : Graph) (D : SetList) :=
  es.find? fun e => e.all fun i => decide (i∉D)

theorem complete : missing es D=none ↔ Covers es D := by
  simp only [missing,List.find?_eq_none,List.all_eq_true,decide_eq_true_eq,Covers]
  constructor
  · intro h l m
    apply Classical.byContradiction
    exact fun n => h l m (fun i w a => n ⟨i,w,a⟩)
  intro h l m r
  obtain ⟨i,w,a⟩ := h l m
  exact r i w a

theorem fresh (q : missing es D=some e) : ∀ i∈e, i∉D := by
  have h := List.find?_some q
  simpa only [List.all_eq_true,decide_eq_true_eq] using h

def front (es : Graph) (us : List Nat) : Nat → SetList → List SetList
  | 0, D => if (missing es D).isSome then [] else [D]
  | n+1, D =>
    match missing es D with
    | none => [D]
    | some e => (e.filter (· ∈ us)).flatMap fun i => front es us n (i::D)

theorem frontLaw (h : D⊆us) (q : D.Nodup) (m : B∈front es us n D) :
    D⊆B ∧ B⊆us ∧ B.Nodup ∧ B.length≤D.length+n ∧ Covers es B := by
  induction n generalizing D with
  | zero =>
    rw [front] at m
    cases z : missing es D with
    | none =>
      have e : B=D := by simpa [z] using m
      subst B
      exact ⟨List.Subset.refl _,h,q,Nat.le_refl _,complete.mp z⟩
    | some e => simp [z] at m
  | succ n ih =>
    rw [front] at m
    split at m
    · rename_i z
      obtain rfl := List.mem_singleton.mp m
      exact ⟨List.Subset.refl _,h,q,by omega,complete.mp z⟩
    rename_i e z
    obtain ⟨i,b,g⟩ := List.mem_flatMap.mp m
    obtain ⟨r,p⟩ := List.mem_filter.mp b
    obtain ⟨y,c,d,l,w⟩ := ih (List.cons_subset.mpr ⟨of_decide_eq_true p,h⟩)
      (List.nodup_cons.mpr ⟨fresh z _ r,q⟩) g
    rw [List.length_cons] at l
    exact ⟨fun _ a => y (List.mem_cons_of_mem _ a),c,d,by omega,w⟩

theorem extend (c : Covers es A) (q : D.Nodup) (s : D⊆A) (e : SetList) (w : missing es D=some e) :
      ∃ i∈e, (i::D).Nodup ∧ (i::D)⊆A := by
  obtain ⟨i,p,u⟩ := c _ (List.mem_of_find?_eq_some w)
  exact ⟨_,p,List.nodup_cons.mpr ⟨fresh w _ p,q⟩,List.cons_subset.mpr ⟨u,s⟩⟩

theorem below (h : A⊆us) (c : Covers es A) (b : A.length≤D.length+n)
    (q : D.Nodup) (s : D⊆A) : ∃ B∈front es us n D, B⊆A := by
  induction n generalizing D with
  | zero =>
    rw [front]
    cases z : missing es D with
    | none => exact ⟨_,List.mem_cons_self,s⟩
    | some e =>
      obtain ⟨i,_,a,u⟩ := extend c q s e z
      have := a.length_le_of_subset u
      simp only [List.length_cons] at this
      omega
  | succ n ih =>
    rw [front]
    split
    · exact ⟨_,List.mem_cons_self,s⟩
    rename_i e w
    obtain ⟨i,p,a,u⟩ := extend c q s e w
    obtain ⟨B,m,t⟩ := ih (D:=i::D) (by rw [List.length_cons];omega) a u
    exact ⟨B,List.mem_flatMap.mpr ⟨i,List.mem_filter.mpr
      ⟨p,decide_eq_true (h (u List.mem_cons_self))⟩,m⟩,t⟩

#print axioms frontLaw
#print axioms below
end Triples
end PairwiseCost
end Residual
end Alignment
end CutModel
