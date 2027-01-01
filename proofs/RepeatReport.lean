import RepeatPrice
namespace Envelope
namespace ForkRepeat
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open ForkLadder ForkLadder.Label
variable {r : Nat}

open EmitGraph

def emit (ids w : Word) (T i r : Nat) : Packet :=
  {ForkLadder.emit ids w T i with inputs:=trial ids T r}

theorem printed : Prints (make ids w T) (edges (emit ids w T i r)) :=
  ForkLadder.printed (i:=i)

theorem outputs (g : Bound (visible ids) (expose ids es) T) (z : Isolated es T)
    (s : Domain ids B i h) (a : ids⊆w) (r : Nat) :
    let p := emit ids w T i r
    let J := Path (make ids w T) (expose ids es)
    ∃ x y, report es p=some (ForkLadder.upper ids T,x,y) ∧
      (∀ c, hit x c=true ↔ Picks J p.inputs c) ∧
      (∀ c, hit y c=true ↔ Picks J (ForkLadder.upper ids T) c) := by
  let p := emit ids w T i r
  have f : Matches ids es (make ids w T) (edges p) :=
    (separated (printed (r:=r)) ForkLadder.legal (sep g ForkLadder.late)).mpr
      (fun x f y e => False.elim ((Nat.not_le_of_gt (z x y e)) (ForkLadder.late _ f)))
  have o : Over (Vis (visible ids) (make ids w T)) p.inputs := fits a
  have d : Over (Vis (visible ids) (make ids w T)) (ForkLadder.upper ids T) :=
    fun _ v => o _ (List.mem_append_right _ v)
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
    (s : Domain ids B i h) (a : ids⊆w) (r : Nat) :
    accept es (emit ids w T i r)=true ↔ verdict ids w T i r (expose ids es) := by
  obtain ⟨x,y,e,r,t⟩ := outputs g z s a r
  simp only [ForkLadder.accept,e,Option.any_some,Bool.and_eq_true,r,t,verdict,retained g s.clean a]
  rfl



def packet (ids : Word) (T i h : Nat) :=
  emit ids (marks ids T i h) T i (more ids i h)

theorem check (g : Bound (visible ids) (expose ids es) T) (z : Isolated es T)
    (s : Domain ids B i h) (l : B≤T) (v : Fits ids es i h) :
    ForkLadder.accept es (packet ids T i h)=true ↔ InClass ids B i es := by
  rw [packet,observe g z s (params s l).1,classify g s l v]

#print axioms outputs
#print axioms check
end ForkRepeat
end Envelope
