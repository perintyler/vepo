import LossAccept
namespace Envelope
namespace ForkLoss
open RankedFork AuditWalk ForkClass ForkHorizon ForkLimited KeepTrial Transcript
variable {ids w hs : Word} {es gs : Edges} {a b x y z c d i B h k m n e : Nat} {tests : List Word}

def opponent (ids : Word) (B i h : Nat) (es : Edges) (job : Word) :=
  Small ids es i h ∧ accepts ids B i h es=false ∧
    ∀ w, read ids es w≠read ids (graph ids B i) w → Charge i h (h+1) job w

theorem adversary (s : Domain ids B i h) (m : w∈queries ids i h) :
    ∃ es, opponent ids B i h es w := by
  have t := Nat.succ_le_succ s.slots
  obtain ⟨x,u,y,v,d,rfl⟩ := shaped (k:=h+1) (h:=h) (i:=i) s.clean t m
  have g : Setup ids x y i B := ⟨s.low,s.pos,s.invisible,u,v,d⟩
  let z := exampleGraph ids x y i B (ForkLimited.depth i h (h+1) y) false
  have a : Fits ids z i h := ForkLimited.fits g s.slots
  refine ⟨prune ids z,sized a,?_,?_⟩
  · apply Bool.eq_false_iff.mpr
    intro e
    have f := (member s).mp ((correct s (fitsOfSmall (sized a))).mp e)
    rw [preserved] at f
    have p := (common unit s.many s.invisible s.pos).mp f
    exact p.2 _ _ u v d ⟨_,u,distance g⟩
  intro w q
  have p := (diff (world s)).mp q
  rw [preserved] at p
  exact ⟨x,y,d,rfl,rival g s.pos p⟩

theorem chargeBound (s : Domain ids B i h)
    (f : ∀ es, Small ids es i h → accepts ids B i h es=false →
      ∃ w∈tests, read ids es w≠read ids (graph ids B i) w) :
    size ids i h≤tests.length := by
  rw [←length s]
  apply ForkLimited.count (i:=i) (Nat.succ_le_succ s.slots) s.slots
    (ForkLimited.unique s.clean (Nat.succ_le_succ s.slots))
  intro j m
  obtain ⟨es,a,b,c⟩ := adversary s m
  obtain ⟨w,q,d⟩ := f es a b
  exact ⟨w,q,c w d⟩

#print axioms adversary
#print axioms chargeBound
end ForkLoss
end Envelope
