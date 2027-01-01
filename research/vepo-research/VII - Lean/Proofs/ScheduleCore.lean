import ReplayLaw
namespace Envelope
namespace HistorySchedule
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay

abbrev Rows := List (Nat × Word)

def Ready : Word → Rows → Prop
  | _,[] => True
  | ids,(x,ps)::rs => x∉ids ∧ ps⊆ids ∧ Ready (ids++[x]) rs

def rows (E : Extension) (w : Word) : Rows := w.map fun i => (i,E.parents i)

variable {ids : Word}

theorem append (h : Ready ids (rows E u)) (t : Ready (ids++u) (rows E v)) :
    Ready ids (rows E (u++v)) := by
  induction u generalizing ids with
  | nil => simpa using t
  | cons i u ih =>
    obtain ⟨a,b,r⟩ := h
    exact ⟨a,b,ih r (by simpa using t)⟩

theorem batch (d : w.Nodup) (h : ∀ i∈w, i∉ids ∧ E.parents i⊆ids) :
    Ready ids (rows E w) := by
  induction w generalizing ids with
  | nil => trivial
  | cons i w ih =>
    obtain ⟨a,b⟩ := h i (by simp)
    obtain ⟨n,r⟩ := List.nodup_cons.mp d
    refine ⟨a,b,ih r ?_⟩
    intro j q
    obtain ⟨e,t⟩ := h j (by simp [q])
    exact ⟨by simp [e,show j≠i by intro z;exact n (z ▸ q)],
      t.trans (List.sublist_append_left _ _).subset⟩

theorem distinctRows (h : Ready ids (rows E w)) :
    w.Nodup ∧ ∀ i∈w, i∉ids := by
  induction w generalizing ids with
  | nil => simp
  | cons i w ih =>
    obtain ⟨a,_,t⟩ := h
    obtain ⟨d,z⟩ := ih t
    refine ⟨List.nodup_cons.mpr ⟨fun p => z i p (by simp),d⟩,?_⟩
    intro j q
    rcases List.mem_cons.mp q with rfl|p
    · exact a
    exact fun r => z j p (List.mem_append.mpr (.inl r))

#print axioms append
#print axioms batch
#print axioms distinctRows
end HistorySchedule
end Envelope
