import DualNoise
namespace Envelope
namespace ForkExit
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
variable {A : Row} {q : Question ids T}

abbrev base (q : Question ids T) (B i : Nat) := Path q.ext (expose ids (graph ids B i))

noncomputable def kept (q : Question ids T) (B i : Nat) :=
  maxima (base q B i) q.word

def records (H G : Row) (w : Word) :=
  maxima H w=maxima G w ∧ Exact H G w ∧ Exact H G (maxima H w)

theorem erase (a : records H G w) : Same H G w := by
  refine ⟨a.1,fun c => and_congr Iff.rfl (exists_congr (a.2.1 c)),?_⟩
  rw [←a.1]
  exact fun c => and_congr Iff.rfl (exists_congr (a.2.2 c))

def separates (q : Question ids T) (B i h : Nat) :=
  ∀ es, admissible ids i h T es → ¬InClass ids B i es →
    ¬records (base q B i) (Path q.ext (expose ids es)) q.word

theorem within (p : x∈kept q B i) : x∈q.word :=
  List.mem_eraseDups.mp (List.mem_filter.mp p).1

theorem short (s : Space ids B i h z j) (l : B≤T) (y : c=i ∨ c=j) :
    ¬q.ext.fresh c := by
  intro f
  have := q.later _ f
  have := s.pos
  have := s.early
  omega

theorem reduction (s : Space ids B i h z j) (l : B≤T) (p : shape ids es i j)
    (q : Question ids T) :
    maxima (Path q.ext (expose ids es)) q.word=kept q B i := by
  apply List.filter_congr
  intro c hc
  have r := q.ok c (List.mem_eraseDups.mp hc)
  have d : ¬ (c=i ∨ c=j) := by
    intro t
    have v := r.resolve_right (short s l t)
    rcases t with rfl|rfl
    · exact s.invisible v
    exact s.free v
  have a : column (expose ids es) (expose ids (graph ids B i)) c c := by
    rintro x n ⟨m,g⟩
    rcases path s p g with ⟨rfl,rfl⟩|⟨e,_⟩
    · exact ⟨m,.start⟩
    exact (d (p _ _ e).2).elim
  have b : column (expose ids (graph ids B i)) (expose ids es) c c := by
    rw [model (world s.toDomain)]
    rintro x n ⟨m,⟨rfl,rfl⟩|⟨_,e,_⟩⟩
    · exact ⟨m,.start⟩
    exact (d (.inl e)).elim
  have v : ∀ x, Reach (Path q.ext (expose ids es)) x c ↔ Reach (base q B i) x c :=
    fun x => ⟨fun ⟨n,u⟩ => ⟨n,lift a (.inl rfl) _ _ u⟩,
              fun ⟨n,u⟩ => ⟨n,lift b (.inl rfl) _ _ u⟩⟩
  apply Bool.eq_iff_iff.mpr
  simp only [decide_eq_true_eq,v]

theorem change (s : Space ids B i h z j) (l : B≤T) (p : shape ids es i j)
    (r : ¬InClass ids B i es) (a : separates q B i h) :
    ¬Exact (base q B i) (Path q.ext (expose ids es)) q.word ∨
    ¬Exact (base q B i) (Path q.ext (expose ids es)) (kept q B i) := by
  apply Classical.byContradiction
  intro t
  have u := Classical.byContradiction fun y => t (.inl y)
  have v := Classical.byContradiction fun y => t (.inr y)
  apply a es (rival s l p) r
  exact ⟨(reduction s l p q).symm,u,v⟩


#print axioms reduction
#print axioms change
end ForkExit
end Envelope
