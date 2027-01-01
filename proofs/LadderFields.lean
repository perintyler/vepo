import LadderReport
namespace Envelope
namespace ForkLadder
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open Label
variable {r : Label}

theorem difference (s : Space ids B i h z j) (l : B≤T) :
    let q := ask s.toDomain T
    let H := ForkExit.base q B i
    ∃ es, admissible ids i h T es ∧ ¬InClass ids B i es ∧
      let G := Path q.ext (expose ids es)
      Exact H G q.word ∧ maxima H q.word=maxima G q.word ∧
        Picks H (maxima H q.word) i ∧ ¬Picks G (maxima G q.word) i := by
  let q := ask s.toDomain T
  obtain ⟨es,g,r,e⟩ := oneFails s l q
  obtain ⟨b,m⟩ := baseline s.toDomain l
  obtain ⟨a,u,_⟩ := tagsLaw (k:=depth ids i h) s.clean b.2.visible
  have t := (classify s.toDomain l (fitsOfSmall b.1) b.2).mpr m
  have f := (not_congr (classify s.toDomain l (fitsOfSmall g.1) g.2)).mpr r
  refine ⟨es,g,r,e,(cut b.2 s.clean a u).trans (cut g.2 s.clean a u).symm,t.2,?_⟩
  intro v
  have sameRaw : Exact (ForkExit.base q B i) (Path q.ext (expose ids es)) q.word := e
  obtain ⟨d,k,p⟩ := t.1
  exact f ⟨⟨d,k,(sameRaw i k).mp p⟩,v⟩

#print axioms difference
#print axioms price
#print axioms check
end ForkLadder
end Envelope
