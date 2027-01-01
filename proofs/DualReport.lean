import DualPacket
namespace Envelope
namespace ForkDual
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}

open EmitGraph

def report (es : Edges) (p : Packet) :=
  let g := es++edges p
  AuditWalk.run g p.inputs (WalkLayers.book g p.inputs)

def accept (es : Edges) (p : Packet) :=
  (report es p).any fun r => hit r.2.1 p.target && hit r.2.2 p.target

theorem outputs (g : Bound (visible ids) (expose ids es) T) (z : Isolated es T)
    (s : Domain ids B i h) (a : ids⊆w) (u : w.Nodup) :
    let p := emit ids w T i
    let J := Path (build ids w T) (expose ids es)
    ∃ x y, report es p=some (upper w T,x,y) ∧
      (∀ c, hit x c=true ↔ Picks J p.inputs c) ∧
      (∀ c, hit y c=true ↔ Picks J (upper w T) c) := by
  let p := emit ids w T i
  have f : Matches ids es (build ids w T) (edges p) :=
    (separated printed legal (sep g late)).mpr
      (fun x f y e => False.elim ((Nat.not_le_of_gt (z x y e)) (late _ f)))
  have o : Over (Vis (visible ids) (build ids w T)) p.inputs := over
  have d : Over (Vis (visible ids) (build ids w T)) (upper w T) :=
    fun _ v => o _ (List.mem_append_right _ v)
  have t := (sameMaxima f o).trans (cut g s.many s.clean a u)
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
    (s : Domain ids B i h) (a : ids⊆w) (u : w.Nodup) :
    accept es (emit ids w T i)=true ↔ test ids w T i (expose ids es) := by
  obtain ⟨x,y,e,r,t⟩ := outputs g z s a u
  simp only [accept,e,Option.any_some,Bool.and_eq_true,r,t,test,cut g s.many s.clean a u]
  rfl

#print axioms outputs
#print axioms observe
end ForkDual
end Envelope
