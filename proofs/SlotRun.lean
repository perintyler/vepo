import SlotExact
namespace Envelope
namespace ForkSlots
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
variable {A : Row} {q : Question ids T}

def trim (es : Edges) (T : Nat) := (inside es T).filter fun e => e.1<T

theorem isolated : EmitGraph.Isolated (trim es T) T :=
  fun _ _ e => of_decide_eq_true (List.mem_filter.mp e).2

theorem trimLaw (g : Bound (visible ids) (expose ids es) T) :
    expose ids (trim es T)=expose ids es := by
  funext x y n
  apply propext
  have u : trim es T⊆es := List.Subset.trans List.filter_sublist.subset List.filter_sublist.subset
  refine ⟨fun r => ⟨r.1,Interval.more u r.2⟩,?_⟩
  rintro ⟨v,p⟩
  refine ⟨v,?_⟩
  induction p with
  | start => exact .start
  | step t e ih =>
    exact .step ih (List.mem_filter.mpr ⟨List.mem_filter.mpr
      ⟨e,decide_eq_true (g.row _ _ _ ⟨v,.step t e⟩).2⟩,decide_eq_true (g.row _ _ _ ⟨v,t⟩).2⟩)

def packet (ids : Word) (T i h : Nat) := ForkLadder.packet ids T i (capacity ids h T)
def accept (ids : Word) (T i h : Nat) (es : Edges) :=
  ForkLadder.accept (trim es T) (packet ids T i h)

theorem check (s : Domain ids B i h) (l : B≤T) (p : Fits ids es i h)
    (g : Bound (visible ids) (expose ids es) T) :
    accept ids T i h es=true ↔ InClass ids B i es := by
  obtain ⟨a,u,_⟩ := tagsLaw (k:=ForkLadder.depth ids i (capacity ids h T)) s.clean g.visible
  have b : Bound (visible ids) (expose ids (trim es T)) T := by rwa [trimLaw g]
  rw [accept,packet,ForkLadder.packet,ForkLadder.observe b isolated s a u,trimLaw g]
  exact criterion s l p g

theorem wide (s : Domain ids B i h) (l : B≤T) (a : Acyclic es) (t : T-ids.length≤h)
    (g : Bound (visible ids) (expose ids es) T) :
    accept ids T i h es=true ↔ InClass ids B i es := by
  have f : Fits ids (inside es T) i h := by
    have := size s l
    refine ⟨fun _ _ p => a _ _ (Interval.more List.filter_sublist.subset p),
      free ids i T,by omega,?_⟩
    intro x y e v
    have q : y<T := of_decide_eq_true (List.mem_filter.mp e).2
    rw [List.mem_cons,atRank]
    grind
  have b : Bound (visible ids) (expose ids (inside es T)) T := by rwa [exposeInside g]
  have t := criterion s l f b
  rw [exposeInside g,member s,exposeInside g,←member s] at t
  obtain ⟨p,u,_⟩ := tagsLaw (k:=ForkLadder.depth ids i (capacity ids h T)) s.clean g.visible
  have c : Bound (visible ids) (expose ids (trim es T)) T := by rwa [trimLaw g]
  rw [accept,packet,ForkLadder.packet,ForkLadder.observe c isolated s p u,trimLaw g]
  exact t

#print axioms trimLaw
#print axioms check
#print axioms wide
end ForkSlots
end Envelope
