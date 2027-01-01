import ExitUnique
namespace Envelope
namespace ForkExit
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
variable {A : Row} {q : Question ids T}

abbrev more (q : Question ids T) (B i j a b : Nat) :=
  Path q.ext (expose ids (both ids B i j a b))

theorem extendPair (s : Space ids B i h z j) (u : a∈ids) (v : b∈ids) :
    sub (base q B i) (more q B i j a b) ∧
      ∀ c, c≠j → column (more q B i j a b) (base q B i) c c := by
  constructor
  · apply monotone
    rintro c y n ⟨p,g⟩
    rcases path s normal g with ⟨rfl,rfl⟩|⟨e,rfl⟩
    · exact ⟨p,.start⟩
    exact ⟨p,.step .start (plus.mpr (.inl e))⟩
  intro c d
  refine lift ?_ (.inl rfl)
  rintro y n ⟨p,g⟩
  rcases path s (paired u v) g with ⟨rfl,rfl⟩|⟨e,rfl⟩
  · exact ⟨p,.start⟩
  exact ⟨p,.step .start ((plus.mp e).resolve_right fun k => d k.2)⟩

def winsFloor (H : Row) (w : Word) (i : Nat) :=
  ∃ n, Sum H w i n ∧ ∀ c k, Sum H w c k → n≤k

theorem pairHit (s : Space ids B i h z j) (l : B≤T) (u : a∈ids) (v : b∈ids)
    (e : ¬Exact (base q B i) (more q B i j a b) w) :
    w≠[] ∧ winsFloor (base q B i) w i ∧
      ∀ y∈w, hit (base q B i) i y a ∨ hit (base q B i) i y b := by
  have f : ¬Exact (more q B i j a b) (base q B i) w :=
    fun t => e fun c n => (t c n).symm
  obtain ⟨p,r⟩ := extendPair (q:=q) s u v
  obtain ⟨c,n,g⟩ := forced p f
  have loss : ¬Sum (base q B i) w c n := fun t => f (preserve p g t)
  have : c=j := Classical.byContradiction fun d => loss (sumCol (r _ d) g.1)
  subst c
  have tr : column (more q B i j a b) (base q B i) j i := by
    intro y k t
    obtain ⟨x,hx,_,m,d,rfl⟩ := last s l (paired u v) (.inr rfl) t
    exact toTarget s l hx d
  have m : ∀ c k, Sum (base q B i) w c k → n≤k := by
    intro c k h
    have := g.2 c k (sumCol (p _) h)
    unfold Before at this
    omega
  refine ⟨?_,⟨n,sumCol tr g.1,m⟩,?_⟩
  · rintro rfl
    exact loss g.1
  intro y t
  obtain ⟨k,d,h⟩ := each g.1 tr (m _) t
  obtain ⟨x,_,a',k',rr,eq⟩ := last s l (paired u v) (.inr rfl) d
  rcases plus.mp a' with z|⟨rfl|rfl,_⟩
  · exact (Nat.ne_of_lt s.early (RankedFork.edge.mp z).2.2).elim
  · exact .inl ⟨k',rr,eq ▸ h⟩
  exact .inr ⟨k',rr,eq ▸ h⟩

#print axioms pairHit
end ForkExit
end Envelope
