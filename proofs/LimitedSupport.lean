import LimitedPrice
namespace Envelope
namespace ForkLimited
open RankedFork AuditWalk ForkClass ForkHorizon
variable {ids w hs : Word} {es : Edges} {a b x y z c d i B h k m n : Nat} {tests : List Word}

def Small (ids : Word) (es : Edges) (i h : Nat) :=
  Acyclic es ∧ ∃ hs : Word, hs.length<h ∧ Covers ids es (i::hs) ∧
    ∀ a b, (a,b)∈es → a∉ids → a∈i::hs

theorem fitsOfSmall (g : Small ids es i h) : Fits ids es i h := by
  obtain ⟨a,v,l,c,_⟩ := g
  exact ⟨a,v,l,c⟩

def prune (ids : Word) (es : Edges) :=
  es.filter fun e => decide (e.1∈ids ∨ e.1∈es.map Prod.snd)

theorem sub : prune ids es ⊆ es := fun _ m => (List.mem_filter.mp m).1

theorem sized (g : Fits ids es i h) : Small ids (prune ids es) i h := by
  obtain ⟨a,v,l,c⟩ := g
  refine ⟨fun _ _ p => a _ _ (Interval.more sub p),v,l,
    fun _ _ p => c _ _ (sub p),?_⟩
  intro x y p f
  have z : x∈ids ∨ x∈es.map Prod.snd := of_decide_eq_true (List.mem_filter.mp p).2
  obtain ⟨⟨u,_⟩,m,rfl⟩ := List.mem_map.mp (z.resolve_left f)
  exact c u _ m f

theorem pruning (u : x∈ids) (p : Walk es x y n) :
    Walk (prune ids es) x y n ∧ (y∈ids ∨ y∈es.map Prod.snd) := by
  induction p with
  | start => exact ⟨.start,.inl u⟩
  | step _ e ih =>
    exact ⟨.step ih.1 (List.mem_filter.mpr ⟨e,decide_eq_true ih.2⟩),
      .inr (List.mem_map.mpr ⟨_,e,rfl⟩)⟩

theorem preserved : expose ids (prune ids es)=expose ids es := by
  funext x y n
  exact propext ⟨fun a => ⟨a.1,Interval.more sub a.2⟩,
    fun a => ⟨a.1,(pruning a.1 a.2).1⟩⟩

def Strict (ids : Word) (B i h k : Nat) (tests : List Word) :=
  (∀ w∈tests, Over (visible ids) w ∧ 2≤w.length ∧ w.length≤k) ∧
  ∀ es, Small ids es i h →
    (∀ w∈tests, Exact (expose ids es) (row (visible ids) B i) w) →
    Through (visible ids) (expose ids es) (row (visible ids) B i) k

theorem interchangeable :
    Strict ids B i h k tests ↔ Certifies ids B i h k tests := by
  constructor
  · intro s
    refine ⟨s.1,fun es g => ?_⟩
    have a := s.2 _ (sized g)
    rwa [preserved] at a
  exact fun s => ⟨s.1,fun es g => s.2 es (fitsOfSmall g)⟩

theorem strictPrice (d : ids.Nodup) (m : Many (visible ids)) (u : Below (visible ids) B)
    (v : i∉ids) (r : i<B) (t : 2≤k) (l : 1≤h) :
    (∃ tests, Strict ids B i h k tests ∧ tests.length≤n) ↔ predicted ids i h k≤n := by
  simp only [interchangeable]
  exact priceLaw d m u v r t l

#print axioms sized
#print axioms preserved
#print axioms interchangeable
#print axioms strictPrice
end ForkLimited
end Envelope
