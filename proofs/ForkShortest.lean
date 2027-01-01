import ForkSuite
namespace Envelope
namespace ForkClass
open RankedFork AuditWalk KeepTrial
variable {ids w : Word} {es : Edges} {I : Nat → Prop} {H G : Row} {a b x y c d i B k m n : Nat}

def distinguish (ids : Word) (es : Edges) (B i : Nat) :=
  (first ids es B i).bind fun k => (suite ids k).find? (mismatch ids es B i)

theorem found (m : Many (visible ids)) (v : World (visible ids) B i)
    (h : first ids es B i=some k) :
    ∃ w, distinguish ids es B i=some w := by
  have t := lower (List.min?_eq_some_iff.mp h).1
  simp only [distinguish,h,Option.bind_some]
  cases e : (suite ids k).find? (mismatch ids es B i) with
  | some w => exact ⟨w,rfl⟩
  | none =>
    exfalso
    apply Nat.lt_irrefl k
    apply (agreementBelow m v h t).mp
    apply allProbes m v unit t
    intro x y u z d
    have a := List.find?_eq_none.mp e _ (listed.mpr ⟨x,u,y,z,d,rfl⟩)
    rw [check v (ports t u z) (by rw [size t];exact t)] at a
    exact Classical.byContradiction a

theorem shortest (m : Many (visible ids)) (v : World (visible ids) B i)
    (e : distinguish ids es B i=some w) :
    Different (visible ids) (expose ids es) (row (visible ids) B i) w ∧
    first ids es B i=some w.length ∧
    ∀ z, Different (visible ids) (expose ids es) (row (visible ids) B i) z → w.length≤z.length := by
  unfold distinguish at e
  cases h : first ids es B i with
  | none => simp [h] at e
  | some k =>
    simp only [h,Option.bind_some] at e
    have t := lower (List.min?_eq_some_iff.mp h).1
    obtain ⟨x,u,y,z,_,rfl⟩ := listed.mp (List.mem_of_find?_eq_some e)
    have o : Over (visible ids) (probe x y k) := ports t u z
    have g : 2≤(probe x y k).length := by rw [size t];exact t
    refine ⟨⟨o,g,(check v o g).mp (List.find?_some e)⟩,?_,?_⟩
    · rw [size t]
    rw [size t]
    exact fun _ => minimal m v h

theorem complete (h : Below (visible ids) B) (m : Many (visible ids))
    (v : World (visible ids) B i) :
    distinguish ids es B i=none ↔ WalkLayers.compare es (graph ids B i) ids=none := by
  rw [WalkLayers.equivalent]
  change _ ↔ InClass ids B i es
  rw [←noDifference h m v]
  constructor
  · intro e
    cases g : first ids es B i with
    | none => rfl
    | some k =>
      obtain ⟨_,a⟩ := found m v g
      simp [e] at a
  intro f
  simp [distinguish,f]

#print axioms shortest
#print axioms complete
end ForkClass
end Envelope
