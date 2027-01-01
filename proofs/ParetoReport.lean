import ParetoExact
namespace Envelope
namespace ForkPareto
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open ForkLadder ForkLadder.Label ForkRepeat ForkWeight ForkReturn
variable {r : Nat}

open EmitGraph


def emit (ids w : Word) (T i r : Nat) : Packet :=
  {ForkLadder.emit ids w T i with inputs:=inputs ids T r}

theorem printed : Prints (make ids w T) (edges (emit ids w T i r)) :=
  ForkLadder.printed (i:=i)

theorem outputs (g : Bound (visible ids) (expose ids es) T) (z : Isolated es T)
    (s : Domain ids B i h) (a : tops ids T r⊆w) :
    let p := emit ids w T i r
    let J := Path (make ids w T) (expose ids es)
    ∃ x y, report es p=some (ForkLadder.upper (tops ids T (min r 1)) T,x,y) ∧
      (∀ c, hit x c=true ↔ Picks J p.inputs c) ∧
      (∀ c, hit y c=true ↔ Picks J (ForkLadder.upper (tops ids T (min r 1)) T) c) := by
  let p := emit ids w T i r
  have f : Matches ids es (make ids w T) (edges p) :=
    (separated (printed (r:=r)) ForkLadder.legal (sep g ForkLadder.late)).mpr
      (fun x f y e => False.elim ((Nat.not_le_of_gt (z x y e)) (ForkLadder.late _ f)))
  have o : Over (Vis (visible ids) (make ids w T)) p.inputs := fun _ v => ForkLadder.over _ (fits a v)
  have d : Over (Vis (visible ids) (make ids w T)) (ForkLadder.upper (tops ids T (min r 1)) T) :=
    fun _ v => o _ (sameSet.mpr (List.mem_append_right _ v))
  have t := (sameMaxima f o).trans (retained g s.clean a)
  cases e : report es p with
  | none => exact ((AuditWalk.reject.mp e) WalkLayers.audited).elim
  | some r =>
    obtain ⟨v,x,y⟩ := r
    obtain ⟨_,m,j,k⟩ := runLaw.mp e
    have := m.trans t
    subst v
    rw [t] at k
    refine ⟨x,y,?_,fun c => (hitLaw j).trans ?_,fun c => (hitLaw k).trans ?_⟩
    · rw [t] at e
      exact e
    · exact and_congr Iff.rfl (exists_congr fun _ => exactScore f o _ _)
    exact and_congr Iff.rfl (exists_congr fun _ => exactScore f d _ _)

theorem observe (g : Bound (visible ids) (expose ids es) T) (z : Isolated es T)
    (s : Domain ids B i h) (a : tops ids T r⊆w) :
    ForkLadder.accept es (emit ids w T i r)=true ↔ verdict ids w T i r (expose ids es) := by
  obtain ⟨x,y,e,r,t⟩ := outputs g z s a
  simp only [ForkLadder.accept,e,Option.any_some,Bool.and_eq_true,r,t,verdict,retained g s.clean a]
  rfl

#print axioms outputs
#print axioms observe
end ForkPareto
end Envelope
