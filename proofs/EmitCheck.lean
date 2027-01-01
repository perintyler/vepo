import EmitBuild
namespace Envelope
namespace EmitGraph
open AuditWalk Leaves
variable {es gs lo hi : Edges} {ids w : Word} {E : Extension} {x y z n c a K T B s : Nat} {H : Row}

variable {p : Packet} {b : Bundle} {f : Book}

def Verified (es : Edges) (p : Packet) (b : Bundle) :=
  Consistent b ∧ Checked (es++edges p) p.inputs (readBook b)

def hit (s : Outcome) (c : Nat) := s.any fun t => t.1 == c

def replay (es : Edges) (p : Packet) (b : Bundle) :=
  (submit (es++edges p) p.inputs b).map fun t => hit t.2.2 p.target

theorem hitLaw {s : Outcome} (a : Answers es w s) :
    hit s c=true ↔ Picks (Walk es) w c := by
  cases s with
  | none =>
    simp only [hit,Option.any_none,Bool.false_eq_true,false_iff]
    rintro ⟨l,n,t⟩
    exact nomatch (a c n).mpr ⟨l,t⟩
  | some z =>
    obtain ⟨y,k⟩ := z
    simp only [hit,Option.any_some,beq_iff_eq]
    constructor
    · rintro rfl
      obtain ⟨l,u⟩ := (a _ _).mp rfl
      exact ⟨l,k,u⟩
    rintro ⟨l,n,u⟩
    exact (Prod.mk.inj (Option.some.inj ((a c n).mpr ⟨l,u⟩))).1

theorem validation : replay es p b=none ↔ ¬Verified es p b := by
  rw [replay,Option.map_eq_none_iff,bad]
  rfl

theorem replayLaw (u : Unreduced es p) (v : Verified es p b) :
    replay es p b=some true ↔ Accepts es p := by
  cases e : submit (es++edges p) p.inputs b with
  | none => exact False.elim ((bad.mp e) v)
  | some z =>
    obtain ⟨w,s,t⟩ := z
    obtain ⟨_,_,rfl,_,a⟩ := submitLaw.mp e
    unfold Unreduced at u
    rw [u] at a
    rw [replay,e,Option.map_some,Option.some.injEq,hitLaw a]
    rfl

theorem diagnostic {g : Bundle} (w : build lo hi ids f=some (some p))
    (a : Verified hi p b) (d : Verified lo p g) :
    replay hi p b=some true ∧ replay lo p g=some false := by
  obtain ⟨_,_,u,y,t⟩ := distinguishes w
  obtain ⟨v,n⟩ := t lo (List.Subset.refl _)
  refine ⟨(replayLaw u a).mpr y,?_⟩
  have z := mt (replayLaw v d).mp n
  cases e : replay lo p g with
  | none => exact False.elim ((validation.mp e) d)
  | some y =>
    cases y with
    | false => rfl
    | true => exact False.elim (z e)

#print axioms validation
#print axioms replayLaw
#print axioms diagnostic
end EmitGraph
end Envelope
