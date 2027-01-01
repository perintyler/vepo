import PanelPacket
namespace Envelope
namespace Panel
open AuditWalk WalkLayers Conformance EmitGraph
variable {es gs us : Edges} {ids w : Word} {x y z n c B : Nat} {r : Test} {pop : List Edges}

variable {ts : List Test}

def key (ts : List Test) (es : Edges) := ts.map (bit es)

def Good (ids : Word) (pop : List Edges) (ts : List Test) :=
  (∀ r∈ts, Origin pop ids r) ∧
  ∀ es∈pop, ∀ gs∈pop, key ts es=key ts gs → Interval.Equivalent ids es gs

theorem exactKey (g : Good ids pop ts) (m : es∈pop) (n : gs∈pop) :
    key ts es=key ts gs ↔ Interval.Equivalent ids es gs :=
  ⟨g.2 _ m _ n,fun u => List.map_congr_left fun r h => constant (validTest (g.1 r h)) u⟩

def offer (ids : Word) (es : Edges) (pop : List Edges) (ts : List Test) :=
  (pop.find? fun gs => key ts es == key ts gs).bind (splitTest ids es)

def extend (ids : Word) (es : Edges) (pop : List Edges) (ts : List Test) :=
  (offer ids es pop ts).toList ++ ts

def select (ids : Word) : List Edges → List Test
  | [] => []
  | es::pop => extend ids es pop (select ids pop)

theorem offered (t : offer ids es pop ts=some r) :
    Origin (es::pop) ids r ∧ ∃ gs∈pop, key ts es=key ts gs ∧ bit es r≠bit gs r := by
  obtain ⟨gs,f,u⟩ := Option.bind_eq_some_iff.mp t
  have m := List.mem_of_find?_eq_some f
  have a := List.find?_some f
  have k := eq_of_beq a
  rcases splitLaw u with p|p
  · exact ⟨⟨es,List.mem_cons_self,p.1⟩,gs,m,k,(different p).2⟩
  exact ⟨⟨gs,List.mem_cons_of_mem _ m,p.1⟩,gs,m,k,Ne.symm (different p).2⟩

theorem retains (u : key (extend ids es pop ts) us=key (extend ids es pop ts) gs) :
    key ts us=key ts gs := by
  unfold extend at u
  cases e : offer ids es pop ts with
  | none => rw [e] at u; exact u
  | some r =>
    rw [e] at u
    exact (List.cons.inj u).2

theorem newRow (g : Good ids pop ts) (m : gs∈pop)
    (u : key (extend ids es pop ts) es=key (extend ids es pop ts) gs) :
    Interval.Equivalent ids es gs := by
  have k := retains u
  cases e : pop.find? (fun q => key ts es == key ts q) with
  | none => exact False.elim (List.find?_eq_none.mp e gs m (beq_iff_eq.mpr k))
  | some q =>
    have j := List.mem_of_find?_eq_some e
    have a := List.find?_some e
    have y := eq_of_beq a
    have z := g.2 q j gs m (y.symm.trans k)
    cases d : splitTest ids es q with
    | none => exact Interval.chain (equal.mp d) z
    | some r =>
      have b : offer ids es pop ts=some r := by simp [offer,e,d]
      have h := validTest (offered b).1
      unfold extend at u
      rw [b] at u
      have ne : bit es r≠bit q r := (splitLaw d).elim
        (fun p => (different p).2) (fun p => Ne.symm (different p).2)
      exact False.elim (ne ((List.cons.inj u).1.trans (constant h z).symm))

#print axioms exactKey
#print axioms newRow
end Panel
end Envelope
