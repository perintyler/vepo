import LadderNodes
namespace Envelope
namespace ForkLadder
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open Label
variable {r : Label}

def level (w : Word) : Label → Nat
  | anchor => 0
  | helper _ => 1
  | mid _ => 2
  | rail x => x+3
  | via _ => w.length+4
  | tip _ => w.length+5

theorem parentLaw (f : r∈labels ids w) (v : y∈parents ids w T r) :
    y∈ids ∨ ∃ t∈labels ids w, code T t=y ∧ level w t < level w r := by
  cases r with
  | anchor => simp [parents] at v
  | helper x =>
    rcases List.mem_cons.mp v with rfl|u
    · exact .inr ⟨anchor,by simp [labels],rfl,by simp [level]⟩
    exact .inl (List.mem_filter.mp u).1
  | mid x =>
    have h : x∈ids := by simpa [labels] using f
    simp [parents] at v
    rcases v with rfl|rfl
    · exact .inl h
    exact .inr ⟨helper _,by simp [labels,h],rfl,by simp [level]⟩
  | rail x =>
    cases x with
    | zero =>
      obtain ⟨x,a,rfl⟩ := List.mem_map.mp v
      exact .inr ⟨mid x,by simp [labels,a],rfl,by simp [level]⟩
    | succ x =>
      have h : x+1 < w.length+1 := by simpa [labels] using f
      exact .inr ⟨rail x,by simp [labels];omega,(List.mem_singleton.mp v).symm,by simp [level]⟩
  | via x =>
    simp [parents] at v
    rcases v with rfl|rfl
    · exact .inr ⟨anchor,by simp [labels],rfl,by simp [level]⟩
    exact .inr ⟨rail w.length,by simp [labels],rfl,by simp [level]⟩
  | tip x =>
    have h : x∈w := by simpa [labels] using f
    rcases List.mem_cons.mp v with rfl|u
    · exact .inr ⟨via x,by simp [labels,h],rfl,by simp [level]⟩
    exact .inl (List.mem_filter.mp u).1

theorem legal : Legal (visible ids) (make ids w T) := by
  let ns := (labels ids w).map (code T)
  refine ⟨⟨(0::ns).max (by simp)+1,fun _ e =>
    Nat.lt_succ_of_le (List.le_max_of_mem (List.mem_cons_of_mem _ e))⟩,
    fun a => level w (readLabel T a),?_⟩
  intro x f y e
  obtain ⟨r,a,rfl⟩ := List.mem_map.mp f
  rw [rowLaw] at e
  rcases parentLaw a e with u|⟨t,b,rfl,d⟩
  · exact .inl u
  exact .inr ⟨existsLabel.mpr b,by simpa only [decode]⟩

#print axioms parentLaw
#print axioms legal
end ForkLadder
end Envelope
