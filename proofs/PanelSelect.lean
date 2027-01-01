import PanelStep
namespace Envelope
namespace Panel
open AuditWalk WalkLayers Conformance EmitGraph
variable {es gs us : Edges} {ids w : Word} {x y z n c B : Nat} {r : Test} {pop : List Edges}

variable {ts : List Test}

theorem step (g : Good ids pop ts) : Good ids (es::pop) (extend ids es pop ts) := by
  constructor
  · intro r m
    rcases List.mem_append.mp m with i|i
    · exact (offered (Option.mem_toList.mp i)).1
    obtain ⟨gs,n,p⟩ := g.1 _ i
    exact ⟨gs,List.mem_cons_of_mem _ n,p⟩
  intro a m b n u
  rcases List.mem_cons.mp m with rfl|ma <;> rcases List.mem_cons.mp n with rfl|nb
  · exact fun _ _ _ _ _ => Iff.rfl
  · exact newRow g nb u
  · exact Interval.reverse (newRow g ma u.symm)
  exact g.2 _ ma _ nb (retains u)

theorem selected : Good ids pop (select ids pop) := by
  induction pop with
  | nil => simp [Good,select]
  | cons es pop ih => exact step ih

theorem history (m : es∈pop) (n : gs∈pop) :
    key (select ids pop) es=key (select ids pop) gs ↔
      Substitutable (visible ids) (expose ids es) (expose ids gs) := by
  rw [exactKey selected m n,full (domain m) (domain n) unit unit]
  rfl

def replays (ids : Word) (pop : List Edges) (late : Nat) (es : Edges) :=
  ((select ids pop).map (printTest pop ids late)).map (verify es)

theorem replay (m : es∈pop) (late : Nat) :
    replays ids pop late es=(key (select ids pop) es).map some := by
  rw [replays,key,List.map_map,List.map_map]
  exact List.map_congr_left fun r t => verified (selected.1 r t) m late

#print axioms history
#print axioms replay
end Panel
end Envelope
