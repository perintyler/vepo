import LossModel
namespace Envelope
namespace ForkLoss
open RankedFork AuditWalk ForkClass ForkHorizon ForkLimited KeepTrial Transcript
variable {ids w hs : Word} {es gs : Edges} {a b x y z c d i B h k m n e : Nat} {tests : List Word}

def queries (ids : Word) (i h : Nat) := schedule ids i h (h+1)
def size (ids : Word) (i h : Nat) := predicted ids i h (h+1)

theorem length (s : Domain ids B i h) : (queries ids i h).length=size ids i h := by
  have t : 2≤h+1 := Nat.succ_le_succ s.slots
  rw [queries,size,bill t,formula t s.slots]

theorem certify (s : Domain ids B i h) (a : Fits ids es i h) :
    InClass ids B i es ↔
      ∀ w∈queries ids i h, read ids es w=read ids (graph ids B i) w := by
  refine ⟨fun p _ _ => right s p,fun p => ?_⟩
  have t : 2≤h+1 := Nat.succ_le_succ s.slots
  obtain ⟨l,g⟩ := sufficient (h:=h) s.clean s.many t s.invisible s.pos
  have q := g es a (fun w m => by
    obtain ⟨o,b,_⟩ := l w m
    exact Classical.byContradiction fun e => (diff (world s)).mpr ⟨o,b,e⟩ (p w m))
  obtain ⟨u,hs,v,c⟩ := a
  exact (member s).mpr ((dag s.many (world s) c u ⟨t,.inl (by omega)⟩).mp q)

def accepts (ids : Word) (B i h : Nat) (es : Edges) :=
  (queries ids i h).all (fun w => decide (read ids es w=read ids (graph ids B i) w))

theorem correct (s : Domain ids B i h) (a : Fits ids es i h) :
    accepts ids B i h es=true ↔ InClass ids B i es := by
  simp [accepts,certify s a]

theorem yes : accepts ids B i h (graph ids B i)=true := by
  simp [accepts]

theorem positive (s : Domain ids B i h) : 0<size ids i h := by
  obtain ⟨x,y,a,b,d⟩ := s.many
  obtain ⟨_,p,_⟩ := selected (i:=i) (h:=h) (ids:=ids) (Nat.succ_le_succ s.slots) a b d
  rw [←length s]
  exact List.length_pos_of_mem p

#print axioms certify
#print axioms correct
#print axioms positive
end ForkLoss
end Envelope
