import LayerGenerate
namespace Envelope
namespace WalkLayers
open AuditWalk
variable {es gs lo hi : Edges} {ids w : Word} {x y z n m k c : Nat} {ds : Sheet}

def sheets (es : Edges) (w : Word) : Bundle :=
  w.eraseDups.map fun x => (x,generate es x)

def book (es : Edges) (w : Word) := readBook (sheets es w)

theorem listed : (x,ds)∈sheets es w ↔ x∈w ∧ ds=generate es x := by
  simp [sheets]
  grind

theorem lookup (h : x∈w) : book es w x=generate es x := by
  unfold book readBook
  cases e : (sheets es w).lookup x with
  | none =>
    have t := List.lookup_eq_none_iff.mp e _ (listed.mpr ⟨h,rfl⟩)
    simp at t
  | some d =>
    obtain ⟨_,_,u,_⟩ := List.lookup_eq_some_iff.mp e
    have t : (x,d)∈sheets es w := by rw [u];simp
    exact (listed.mp t).2

theorem audited : Checked es w (book es w) :=
  fun x m => by rw [lookup m];exact generated

theorem coherent : Consistent (sheets es w) := by
  intro x d t
  obtain ⟨m,rfl⟩ := listed.mp t
  exact lookup m

def observe (es : Edges) (w : Word) : Report :=
  let f := book es w
  let v := reduced f w
  (v,choose f w,choose f v)

theorem submitted : submit es w (sheets es w)=some (observe es w) := by
  simp [submit,unambiguousLaw.mpr coherent,run,auditLaw.mpr
    (show Checked es w (readBook (sheets es w)) from audited),observe,book]

theorem observed {s t : Outcome} {v : Word} : observe es w=(v,s,t) ↔
    v=maxima (Walk es) w ∧ Answers es w s ∧ Answers es v t := by
  have h := submitLaw (es:=es) (w:=w) (b:=sheets es w) (v:=v) (s:=s) (t:=t)
  rwa [submitted,Option.some.injEq,and_iff_right coherent,and_iff_right
    (show Checked es w (readBook (sheets es w)) from audited)] at h

#print axioms audited
#print axioms observed
end WalkLayers
end Envelope
