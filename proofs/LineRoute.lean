import LineLinks
namespace Envelope
namespace HistoryLine
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule

theorem highEnd (h : Bound I H B) (e : Separate I H E) (p : I b) (l : Linked E b w)
    (q : Path E H (w.headD b) c n) (r : B≤c) : c∈w := by
  induction w generalizing n with
  | nil =>
    have t := (fromOld e p).mp q
    exact (Nat.not_le_of_gt (h.row _ _ _ t).2 r).elim
  | cons i w ih =>
    obtain ⟨a,y,z⟩ := l
    rw [List.headD_cons,branch e a,y] at q
    rcases q with t|⟨j,m,d,t,_⟩
    · simp [t.1]
    obtain rfl := List.mem_singleton.mp m
    exact List.mem_cons_of_mem _ (ih z t)

theorem highFrom (h : Bound I H B) (e : Separate I H E) (p : I b) (l : Linked E b w)
    (t : i∈w) (q : Path E H i c n) (r : B≤c) : c∈w := by
  induction w with
  | nil => simp at t
  | cons x w ih =>
    rcases List.mem_cons.mp t with rfl|m
    · exact highEnd h e p l q r
    exact List.mem_cons_of_mem _ (ih l.2.2 m)

theorem hit (l : Linked E b w) (p : i∈w) : Reach (Path E H) (w.headD b) i := by
  induction w with
  | nil => simp at p
  | cons x w ih =>
    obtain ⟨f,a,t⟩ := l
    rcases List.mem_cons.mp p with rfl|m
    · exact ⟨0,.self f⟩
    obtain ⟨d,r⟩ := ih t m
    exact ⟨_,.step f (by rw [List.headD_cons,a];simp) r⟩

theorem toOld (e : Separate I H E) (p : I b) (l : Linked E b w) (r : c∉w) :
    Path E H (w.headD b) c n ↔ ∃ d, H b c d ∧ n=d+w.length := by
  induction w generalizing n with
  | nil => simp [fromOld e p]
  | cons i w ih =>
    obtain ⟨f,a,t⟩ := l
    obtain ⟨m,g⟩ : c≠i ∧ c∉w := by simpa using r
    rw [List.headD_cons,branch e f,a]
    constructor
    · rintro (⟨q,_⟩|⟨j,z,u,q,rfl⟩)
      · exact (m q).elim
      obtain rfl := List.mem_singleton.mp z
      obtain ⟨d,y,rfl⟩ := (ih t g).mp q
      exact ⟨d,y,by simp [Nat.add_assoc]⟩
    rintro ⟨d,y,rfl⟩
    exact .inr ⟨w.headD b,by simp,d+w.length,(ih t g).mpr ⟨d,y,rfl⟩,
      by simp [Nat.add_assoc]⟩

#print axioms highEnd
#print axioms highFrom
#print axioms hit
#print axioms toOld
end HistoryLine
end Envelope
