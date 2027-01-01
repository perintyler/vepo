import ExitCount
namespace Envelope
namespace ForkExit
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
variable {A : Row} {q : Question ids T}

def decides (r : ForkDual.Sense ids T) (B i h : Nat) :=
  ∀ es, admissible ids i h T es → (r.bit es=true ↔ InClass ids B i es)

theorem tested (s : Domain ids B i h) (l : B≤T) {r : ForkDual.Sense ids T}
    (d : decides r B i h) : separates r.ask B i h := by
  intro es a p e
  obtain ⟨u,v⟩ := baseline s l
  apply p
  rw [←d es a,←r.faithful _ _ (erase e)]
  exact (d _ u).mpr v

theorem positions (s : Space ids B i h z j) (l : B≤T) (p : separates q B i h) :
    2*ids.length≤q.word.eraseDups.length ∧ q.word.eraseDups.length≤q.word.length := by
  obtain ⟨a,b⟩ := counts s l p
  exact ⟨by omega,(Arms.distinct _).length_le_of_subset fun _ h => List.mem_eraseDups.mp h⟩

theorem feasible (s : Domain ids B i h) (l : B≤T) :
    ∃ r : ForkDual.Sense ids T, decides r B i h ∧
      r.ask.word.length=ids.length+max ids.length (h+1) := by
  refine ⟨ForkDual.joint s l,?_,?_⟩
  · intro es a
    classical
    simpa [ForkDual.joint] using (ForkDual.dagCall s a.2 l (fitsOfSmall a.1))
  change (ForkDual.raw ids (tags ids T (h+1)) T).length=_
  have v : Below (visible ids) T := fun _ a => Nat.lt_of_lt_of_le (s.low _ a) l
  simp [ForkDual.raw,ForkDual.upper,(tagsLaw s.clean v (k:=h+1)).2.2]

theorem price (s : Space ids B i h z j) (l : B≤T) (t : h+1≤ids.length) :
    ((∃ r : ForkDual.Sense ids T, decides r B i h ∧ r.ask.word.length≤n) ↔ 2*ids.length≤n) ∧
    ((∃ q : Question ids T, separates q B i h ∧ q.word.eraseDups.length≤n) ↔
      2*ids.length≤n) := by
  have a : (∃ r : ForkDual.Sense ids T, decides r B i h ∧ r.ask.word.length≤n) →
      (∃ q : Question ids T, separates q B i h ∧ q.word.eraseDups.length≤n) := by
    rintro ⟨r,d,b⟩
    have v := tested s.toDomain l d
    exact ⟨_,v,Nat.le_trans (positions s l v).2 b⟩
  have b : (∃ q : Question ids T, separates q B i h ∧ q.word.eraseDups.length≤n) →
      2*ids.length≤n := by
    rintro ⟨q,d,v⟩
    exact Nat.le_trans (positions s l d).1 v
  have c : 2*ids.length≤n →
      (∃ r : ForkDual.Sense ids T, decides r B i h ∧ r.ask.word.length≤n) := by
    intro v
    obtain ⟨r,d,u⟩ := feasible s.toDomain l
    exact ⟨r,d,by omega⟩
  exact ⟨⟨b ∘ a,c⟩,⟨b,a ∘ c⟩⟩

#print axioms tested
#print axioms positions
#print axioms feasible
#print axioms price
end ForkExit
end Envelope
