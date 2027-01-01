import OneBackup
namespace Envelope
namespace ForkOne
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}

def cost (ids w : Word) (H : Row) (c n : Nat) :=
  ∃ a b, Sum (fallback ids H) ids c a ∧ Sum (avoid ids H) w c b ∧ n=a+b

def accepts (ids w : Word) (H : Row) (i : Nat) :=
  cost ids w H i (ids.length+w.length) ∧
  ∀ c n, cost ids w H c n → Before (ids.length+w.length) i n c

def linkRule (ids : Word) (H : Row) (i : Nat) :=
  linked ids H i ∧ ∀ c, c∉ids → linked ids H c → i≤c

theorem lowerCost (r : UnitRows (visible ids) H) (v : c∉ids)
    (s : cost ids w H c n) :
    ids.length+w.length≤n ∧ (n=ids.length+w.length → linked ids H c) := by
  obtain ⟨a,b,p,q,rfl⟩ := s
  have := (ones (unitRow r) (fun _ h => h) v p).1
  have := (ForkPool.low r v q).1
  refine ⟨by omega,fun e => (direct r v).mp ?_⟩
  rwa [←show a=ids.length by omega]

theorem pay (r : UnitRows (visible ids) H) (m : Many (visible ids))
    (v : c∉ids) (l : linked ids H c) : cost ids w H c (ids.length+w.length) :=
  ⟨_,_,(direct r v).mpr l,ForkPool.target m l,rfl⟩

theorem law (r : UnitRows (visible ids) H) (m : Many (visible ids)) (v : i∉ids)
    (d : ids.Nodup) (a : ids⊆w) (u : w.Nodup) :
    accepts ids w H i ↔ linkRule ids H i ∧ Limit (visible ids) H i (w.length+1) := by
  have f := fun c (p : c∈ids) => inside r p (fun _ m => m) d p
  have t := ForkPool.many m
  constructor
  · rintro ⟨s,b⟩
    refine ⟨⟨(lowerCost r v s).2 rfl,?_⟩,?_⟩
    · intro c k l
      have := b c _ (pay r m k l)
      unfold Before at this
      omega
    intro x y h k j n p
    have z := b y _ ⟨_,_,(f y k).1,across r h k j p u (a k),rfl⟩
    unfold Before at *
    omega
  rintro ⟨l,z⟩
  refine ⟨pay r m v l.1,?_⟩
  intro c n p
  by_cases h : c∈ids
  · obtain ⟨e,b,p,q,rfl⟩ := p
    obtain ⟨j,⟨x,xv,ne,g⟩,le⟩ := entry q (a h)
    have := z x c xv h ne j g
    have := (f c h).2 e p
    unfold Before at *
    omega
  obtain ⟨b,s⟩ := lowerCost r h p
  rcases Nat.eq_or_lt_of_le b with e|e
  · exact .inr ⟨e,l.2 c h (s e.symm)⟩
  exact .inl e

#print axioms lowerCost
#print axioms law
end ForkOne
end Envelope
