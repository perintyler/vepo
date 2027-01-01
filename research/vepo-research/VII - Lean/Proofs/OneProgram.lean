import OnePacket
namespace Envelope
namespace ForkOne
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}

open EmitGraph

theorem fixed (g : Bound (visible ids) H T) (d : ids.Nodup) (u : w.Nodup) :
    maxima (Path (build ids w T) H) (tips ids w T)=tips ids w T := by
  classical
  unfold maxima
  rw [noDup (distinct d u)]
  apply List.filter_eq_self.mpr
  intro y m
  apply decide_eq_true
  rintro x _ ne ⟨_,p⟩
  exact ne (Attached.stranded g late (fringe g.visible m) p)

theorem payload (g : Bound (visible ids) (expose ids es) T) (z : Isolated es T)
    (d : ids.Nodup) (u : w.Nodup) :
    Unreduced es (emit ids w T i) ∧
    (observe es (emit ids w T i)=true ↔
    Picks (Path (build ids w T) (expose ids es)) (tips ids w T) i) := by
  have a : Matches ids es (build ids w T) (edges (emit ids w T i)) :=
    (separated printed legal (sep g late)).mpr
      (fun x f y m => False.elim ((Nat.not_le_of_gt (z x y m)) (late _ f)))
  have t : Over (Vis (visible ids) (build ids w T)) (tips ids w T) :=
    fun _ m => .inr (List.mem_append_right _ m)
  have e : Unreduced es (emit ids w T i) := (sameMaxima a t).trans (fixed g d u)
  exact ⟨e,(truth e).trans (and_congr_right fun _ => exists_congr fun _ => exactScore a t _ _)⟩

def program (ids : Word) (i h T : Nat) (cyclic : Bool) :=
  let k := if cyclic then h+1 else h
  if hard ids i h then [ForkPool.first ids T i,second ids T i (k+1)]
  else [emit ids (tags ids T k) T i]

def play (ids : Word) (es : Edges) (i h T : Nat) (cyclic : Bool) :=
  (ForkGate.trace es (program ids i h T cyclic)).all id

variable {cyclic : Bool}

theorem length : (program ids i h T cyclic).length=price ids i h := by
  by_cases a : hard ids i h=true <;> simp [program,price,a]

theorem valid (s : Domain ids B i h) (g : Bound (visible ids) (expose ids es) T)
    (z : Isolated es T) (b : i<T) : ForkGate.valid es (program ids i h T cyclic) := by
  by_cases a : hard ids i h=true <;> simp only [program,a,ite_true]
  · exact (ForkPool.run s g z b).1
  exact ⟨(payload g z s.clean (tagsLaw s.clean g.visible).2.1).1,trivial⟩

theorem choose (a : hard ids i h=true) :
    play ids es i h T cyclic=true ↔
    ForkPool.classify ids es T i ((if cyclic then h+1 else h)+1)=true := by
  simp [play,program,a,ForkGate.trace,ForkPool.classify,pairBits]

theorem one (a : ¬hard ids i h=true) :
    play ids es i h T cyclic=true ↔
      observe es (emit ids (tags ids T (if cyclic then h+1 else h)) T i)=true := by
  simp [play,program,a,ForkGate.trace]

#print axioms length
#print axioms valid
end ForkOne
end Envelope
