import OneProgram
namespace Envelope
namespace ForkOne
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}

open EmitGraph

theorem check (s : Domain ids B i h) (a : Fits ids es i h)
    (g : Bound (visible ids) (expose ids es) T) (z : Isolated es T) (b : i<T) :
    play ids es i h T false=true ↔ InClass ids B i es := by
  by_cases d : hard ids i h=true
  · exact (choose d).trans (ForkPool.check s a g z b)
  have u := (tagsLaw (k:=h) s.clean g.visible).2.1
  exact (one d).trans ((payload g z s.clean u).2.trans
    (single s (fun p => d ((hardLaw s).mpr p)) a g b))

theorem more (s : Domain ids B i h) (a : ¬Hard ids B i h)
    (l : hs.length<h) (p : Covers ids es (i::hs))
    (g : Bound (visible ids) (expose ids es) T) (b : i<T) :
    let w := tags ids T (h+1)
    Picks (Path (build ids w T) (expose ids es)) (tips ids w T) i ↔ InClass ids B i es := by
  obtain ⟨u,v,e⟩ := tagsLaw (k:=h+1) s.clean g.visible
  exact (win s g b unit u).trans ((horizonOne s a l p u v).trans
    ((horizon s.many (world s) (hidden p) ⟨by omega,.inl (by simp;omega)⟩).trans (member s).symm))

theorem cyclicCase (s : Domain ids B i h) (l : hs.length<h) (p : Covers ids es (i::hs))
    (g : Bound (visible ids) (expose ids es) T) (z : Isolated es T) (b : i<T) :
    play ids es i h T true=true ↔ InClass ids B i es := by
  by_cases d : hard ids i h=true
  · exact (choose d).trans (ForkPool.checkCycles s (List.length_cons ▸ l) p g z b)
  have u := (tagsLaw (k:=h+1) s.clean g.visible).2.1
  exact (one d).trans ((payload g z s.clean u).2.trans
    (more s (fun q => d ((hardLaw s).mpr q)) l p g b))

#print axioms check
#print axioms cyclicCase
end ForkOne
end Envelope
