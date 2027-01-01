import LadderPacket
namespace Envelope
namespace ForkLadder
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open Label
variable {r : Label}

open EmitGraph


def report (es : Edges) (p : Packet) :=
  let g := es++edges p
  AuditWalk.run g p.inputs (WalkLayers.book g p.inputs)

def accept (es : Edges) (p : Packet) :=
  (report es p).any fun r => hit r.2.1 p.target && hit r.2.2 p.target

theorem outputs (g : Bound (visible ids) (expose ids es) T) (z : Isolated es T)
    (s : Domain ids B i h) (a : ids⊆w) (u : w.Nodup) :
    let p := emit ids w T i
    let J := Path (make ids w T) (expose ids es)
    ∃ x y, report es p=some (upper w T,x,y) ∧
      (∀ c, hit x c=true ↔ Picks J p.inputs c) ∧
      (∀ c, hit y c=true ↔ Picks J (upper w T) c) := by
  let p := emit ids w T i
  have f : Matches ids es (make ids w T) (edges p) :=
    (separated printed legal (sep g late)).mpr
      (fun x f y e => False.elim ((Nat.not_le_of_gt (z x y e)) (late _ f)))
  have o : Over (Vis (visible ids) (make ids w T)) p.inputs := over
  have d : Over (Vis (visible ids) (make ids w T)) (upper w T) :=
    fun _ v => o _ (List.mem_append_right _ v)
  have t := (sameMaxima f o).trans (cut g s.clean a u)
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
  simp only [accept,e,Option.any_some,Bool.and_eq_true,r,t,test,cut g s.clean a u]
  rfl


def packet (ids : Word) (T i h : Nat) := emit ids (tags ids T (depth ids i h)) T i

theorem check (g : Bound (visible ids) (expose ids es) T) (z : Isolated es T)
    (s : Domain ids B i h) (l : B≤T) (r : Fits ids es i h) :
    accept es (packet ids T i h)=true ↔ InClass ids B i es := by
  obtain ⟨a,u,_⟩ := tagsLaw (k:=depth ids i h) s.clean g.visible
  rw [packet,observe g z s a u,classify s l r g]

theorem bill (s : Domain ids B i h) (l : B≤T) :
    let p := packet ids T i h
    p.inputs.Nodup ∧ p.rows.length=2+2*ids.length+3*width ids i h ∧
    p.inputs.length=ids.length+width ids i h ∧ (p.rows.map Prod.fst).Nodup := by
  have b : Below (visible ids) T := fun _ v => Nat.lt_of_lt_of_le (s.low _ v) l
  obtain ⟨_,u,e⟩ := tagsLaw (k:=depth ids i h) s.clean b
  refine ⟨distinct s.clean u,?_,?_,?_⟩
  · rw [packet,size.1,e];rfl
  · rw [packet,size.2,e];rfl
  simp only [packet,emit,List.map_map,Function.comp_def]
  change (List.map id _).Nodup
  rw [List.map_id]
  exact distinctRows s.clean u

#print axioms outputs
#print axioms check
#print axioms bill
end ForkLadder
end Envelope
