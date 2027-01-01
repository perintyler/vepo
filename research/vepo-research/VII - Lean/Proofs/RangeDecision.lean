import RangeAudit
namespace Envelope
namespace Interval
open AuditWalk
variable {lo mid hi : Edges} {D : Labels} {x y z a b c n m k : Nat} {ids w : Word}

variable {f g : Book} {B : Nat}

theorem subBound (h : Bound (visible ids) (expose ids hi) B) (l : lo ⊆ hi) :
    Bound (visible ids) (expose ids lo) B :=
  ⟨h.visible,fun _ _ _ v => h.row _ _ _ ⟨v.1,more l v.2⟩⟩

theorem allHistories (a : lo ⊆ hi) (b : Checked hi ids f) :
    oneBook lo hi ids f=some true ↔
      ∀ u v, Between lo hi u → Between lo hi v →
        Substitutable (visible ids) (expose ids u) (expose ids v) := by
  have h : Bound (visible ids) (expose ids hi) (cut ids f f) := bounded b (.inl rfl)
  rw [oneLaw,and_iff_right a,and_iff_right b]
  unfold Uniform Equivalent
  exact forall_congr' fun _ => forall_congr' fun _ => imp_congr_right fun u =>
    imp_congr_right fun v => (full (subBound h u.2) (subBound h v.2) unit unit).symm

theorem compare (a : lo ⊆ hi) (b : Checked hi ids f) (c : Checked lo ids g) :
    oneBook lo hi ids f=some true ↔ decideHistory ids lo hi g f=some none := by
  have h : Bound (visible ids) (expose ids hi) (cut ids f f) := bounded b (.inl rfl)
  rw [same,full (subBound h a) h unit unit,oneLaw,interval a]
  simp [a,b,c,Equivalent]

theorem distinguishes (b : Checked lo ids g) (e : oneBook lo hi ids f=some false) :
    ∃ c, decideHistory ids lo hi g f=some (some c) ∧
      Duel.Correct (visible ids) (cut ids g f) (expose ids lo) (expose ids hi) c := by
  obtain ⟨l,t,_⟩ := ambiguous.mp e
  cases u : decideHistory ids lo hi g f with
  | none => exact False.elim ((refusal.mp u) ⟨b,t⟩)
  | some d =>
    cases d with
    | none =>
      have := (compare l t b).mpr u
      simp [e] at this
    | some c => exact ⟨c,rfl,(witness u).2.2⟩

#print axioms allHistories
#print axioms distinguishes
end Interval
end Envelope
