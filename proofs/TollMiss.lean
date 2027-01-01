import TollSum
namespace Envelope
namespace ForkToll
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open ForkExit
variable {A : Row} {q : Question ids T}

theorem memberMiss :
    a∈misses H i y w ↔ a∈w ∧ ¬ForkExit.hit H i a y := by
  simp only [misses,List.mem_filter,decide_eq_true_eq]

theorem enoughRaw (s : Space ids B i h z j) (l : B≤T) (p : ForkExit.separates q B i h)
    (v : y∈ids) :
    ids.length≤(misses (ForkExit.base q B i) i y q.word).length := by
  let ports := ids.erase y
  have d : ports.Nodup := s.clean.sublist List.erase_sublist
  have sub : ports⊆ids := List.erase_sublist.subset
  have len : ports.length=ids.length-1 := List.length_erase_of_mem v
  obtain ⟨w,hw,m,u,f⟩ := ForkExit.select (w:=q.word)
    (fun x a => single ids (ForkExit.base q B i) i a x) d
    (fun _ b => rawSolo s l p (sub b))
    (fun _ a _ _ _ _ c g => g.2 _ (sub a) c.1)
  obtain ⟨a,b,e⟩ := omitted s l p y
  have c : (a::w).Nodup := by
    refine List.nodup_cons.mpr ⟨?_,hw⟩
    intro h
    obtain ⟨_,r,g⟩ := f _ h
    exact removedSolo s l p (sub r) g b
  have t : a::w⊆misses (ForkExit.base q B i) i y q.word := by
    intro q' h
    rcases List.mem_cons.mp h with rfl|r
    · exact memberMiss.mpr ⟨within b,e⟩
    obtain ⟨x,hx,g⟩ := f _ r
    refine memberMiss.mpr ⟨u r,fun k => ?_⟩
    exact s.clean.not_mem_erase (g.2 y v k ▸ hx)
  have := c.length_le_of_subset t
  simp only [List.length_cons] at this
  omega

theorem enoughKept (s : Space ids B i h z j) (l : B≤T) (p : ForkExit.separates q B i h)
    (y : Nat) : 1≤(misses (ForkExit.base q B i) i y (ForkExit.kept q B i)).length := by
  obtain ⟨a,b,e⟩ := omitted s l p y
  have r := memberMiss.mpr ⟨b,e⟩
  exact List.length_pos_of_mem r

#print axioms enoughRaw
#print axioms enoughKept
end ForkToll
end Envelope
