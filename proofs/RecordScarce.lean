import RecordDomain
namespace CutModel
namespace Alignment
open Records

def retain (x : Letter) := !(x==some 0 || x==some 1)

theorem starts (c : Letter) (v : Word) (h : (c::v).Sublist (text true true))
    (n : (c::v).length=5) : c=some 2 ∨ c=none := by
  change (c::v).Sublist (some 2::none::none::[some 4,some 3,none,none]) at h
  rcases List.sublist_cons_iff.mp h with h|⟨u,e,_⟩
  · rcases List.sublist_cons_iff.mp h with h|⟨u,e,_⟩
    · rcases List.sublist_cons_iff.mp h with h|⟨u,e,_⟩
      · have := h.length_le
        simp at this n
        omega
      simp_all
    simp_all
  simp_all

theorem before (t : Word) (c : Letter) (v : Word) (e : t.filter retain=c::v)
    (k : c≠some 4) (g : List.Sublist [some 4,some 1] t) :
    List.Sublist [c,some 4,some 1] t := by
  induction t with
  | nil => simp at g
  | cons x t ih =>
    by_cases h : retain x
    · simp [h] at e
      obtain ⟨rfl,_⟩ := e
      rcases List.sublist_cons_iff.mp g with d|⟨r,b,_⟩
      · exact d.cons_cons _
      simp_all
    simp [h] at e
    rcases List.sublist_cons_iff.mp g with d|⟨r,b,_⟩
    · exact (ih e d).cons _
    obtain ⟨rfl,_⟩ := List.cons.inj b
    contradiction

theorem scarce (t : Word) :
    score t (text true true)≤2*score t (text true false)+1 := by
  have c := cap t [some 2,none,none,some 4] [some 3,none,none]
  have d := cap t [some 3] [none,none]
  have h := fit t [some 3]
  have i := more t (by decide : List.Sublist [some 2,none,none,some 4] (text true false))
  have j := more t (by decide : List.Sublist [none,none] (text true false))
  change score t (text true true)≤_ at c
  change score t [some 3,none,none]≤_ at d
  simp only [List.length_cons,List.length_nil] at h
  omega

#print axioms scarce
end Alignment
end CutModel
