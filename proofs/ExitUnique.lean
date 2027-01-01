import ExitMinimum
namespace Envelope
namespace ForkExit
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
variable {A : Row} {q : Question ids T}

def single (ids : Word) (H : Row) (i y x : Nat) :=
  hit H i y x ∧ ∀ c∈ids, hit H i y c → c=x

theorem solo (s : Space ids B i h x j) (l : B≤T)
    (e : ¬Exact (base q B i) (Path q.ext (expose ids (dropEdge ids i x))) w) :
    ∃ y∈w, single ids (base q B i) i y x := by
  have z := ForkPool.extend (trap s) (short (q:=q) s l (.inr rfl))
  obtain ⟨c,n,b⟩ := forced z.small e
  have t : ¬Sum (Path q.ext (expose ids (dropEdge ids i x))) w c n :=
    fun p => e (preserve z.small b p)
  have : c=i := Classical.byContradiction fun d => t (sumCol (z.keep _ d) b.1)
  subst c
  obtain ⟨y,r,m,v,h⟩ := loss (H:=base q B i)
    ⟨b.1,fun k g => by have := b.2 i k g;unfold Before at this;omega⟩ t
  have u : ∀ a∈ids, hit (base q B i) i y a → a=x := by
    rintro a p ⟨k,g,f⟩
    apply Classical.byContradiction
    intro d
    have eq := Nat.le_antisymm (v.2 _ f.1) (f.2 _ v.1)
    apply h
    rw [eq]
    exact onward s l p (removed.mpr ⟨p,d,rfl⟩) g
  obtain ⟨a,p,_,k,g,jj⟩ := last s l normal (.inl rfl) v.1
  have f : hit (base q B i) i y a := ⟨k,g,jj ▸ v⟩
  exact ⟨y,r,u a p f ▸ f,u⟩

theorem rawSolo (s : Space ids B i h z j) (l : B≤T) (p : separates q B i h)
    (hx : x∈ids) : ∃ y∈q.word, single ids (base q B i) i y x := by
  have a := across s hx
  rcases change s l left (rejectLeft a) p with e|e
  · exact solo a l e
  obtain ⟨y,r,f⟩ := solo a l e
  exact ⟨y,within r,f⟩

#print axioms solo
#print axioms rawSolo
end ForkExit
end Envelope
