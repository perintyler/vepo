import SkewConfig
namespace Envelope
namespace ForkSkew
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open ForkLadder ForkLadder.Label ForkRepeat ForkWeight
variable {r : Nat}

open ForkSlots in
theorem limited (g : Bound (visible ids) (expose ids es) T)
    (s : Domain ids B i h) (l : B≤T) (v : Fits ids es i h) (p : ids.length<capacity ids h T) :
    verdict ids (layers ids T (capacity ids h T)) T i (rounds ids (capacity ids h T)) (expose ids es) ↔
      InClass ids B i es := by
  have u := shrink s l
  have b : Bound (visible ids) (expose ids (inside es T)) T := by rwa [exposeInside g]
  have t := longLaw b u l (ForkSlots.fits s l v) p
  rwa [exposeInside g,member u,exposeInside g,←member s] at t

def ask (s : Domain ids B i h) (l : B≤T) (p : ids.length<h) : Question ids T := by
  let w := layers ids T h
  refine ⟨make ids w T,inputs ids T i (rounds ids h),ForkLadder.legal,ForkLadder.late,?_,?_⟩
  · exact fun _ f => ForkRepeat.fits (config s l p).1 _ (mem.mp f)
  have := ForkPool.many s.many
  simp only [inputs,trial,List.length_append,ForkLadder.upper,List.length_map]
  omega

noncomputable def sense (s : Domain ids B i h) (l : B≤T) (p : ids.length<h) : ForkDual.Sense ids T := by
  classical
  refine ⟨ask s l p,fun es => decide (verdict ids (layers ids T h) T i (rounds ids h) (expose ids es)),?_⟩
  intro es gs p
  apply Bool.eq_iff_iff.mpr
  rw [decide_eq_true_eq,decide_eq_true_eq]
  exact and_congr (p.2.1 i) (p.2.2 i)

theorem attain (s : Domain ids B i h) (l : B≤T) :
    ∃ r : ForkDual.Sense ids T, ForkExit.decides r B i h ∧
      r.ask.word.eraseDups.length=2*ids.length ∧
      r.ask.word.length=minimumLength ids i (ForkSlots.capacity ids h T) := by
  by_cases b : ids.length<ForkSlots.capacity ids h T
  · refine ⟨sense (ForkSlots.shrink s l) l b,?_,lengths s.clean b⟩
    intro es p
    classical
    simpa [sense] using limited p.2 s l (fitsOfSmall p.1) b
  obtain ⟨u,d,g⟩ := ForkWeight.witness s l
  exact ⟨_,u,d,g.trans (matchesLength (.inl (Nat.le_of_not_gt b)))⟩

theorem price (s : Space ids B i h z j) (l : B≤T) :
    ((∃ r : ForkDual.Sense ids T, ForkExit.decides r B i h ∧ withinBudget r.ask n) ↔
      minimumLength ids i (ForkSlots.capacity ids h T)≤n) ∧
    ((∃ q : Question ids T, ForkExit.separates q B i h ∧ withinBudget q n) ↔
      minimumLength ids i (ForkSlots.capacity ids h T)≤n) := by
  obtain ⟨r,u,d,g⟩ := attain s.toDomain l
  exact ForkWeight.transfer s l ⟨r,u,Nat.le_of_eq d,Nat.le_of_eq g⟩

#print axioms attain
#print axioms price
end ForkSkew
end Envelope
