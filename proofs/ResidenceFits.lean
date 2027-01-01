import FrontierReuse
namespace Cache
namespace Residence
open Envelope Envelope.HistoryFrontierTags
variable {X K E : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

theorem weight (w : X → Nat) (u : l.Nodup) (s : l⊆p) :
    (l.map w).sum≤(p.map w).sum := by
  induction l generalizing p with
  | nil => simp
  | cons a l ih =>
    obtain ⟨b,c,rfl⟩ := List.append_of_mem (s (List.mem_cons_self ..))
    obtain ⟨z,v⟩ := List.nodup_cons.mp u
    have q : l⊆b++c := by
      intro y e
      have m := s (List.mem_cons_of_mem _ e)
      simp only [List.mem_append,List.mem_cons] at m ⊢
      rcases m with t|rfl|t
      · exact .inl t
      · exact False.elim (z e)
      exact .inr t
    have := ih v q
    simp only [List.map_append,List.map_cons,List.sum_cons,List.sum_append] at *
    omega

theorem shrink (v : Fits src p) (u : l.Nodup) (s : l⊆p) : Fits src l :=
  ⟨u,Nat.le_trans (u.length_le_of_subset s) v.2.1,
    Nat.le_trans (weight _ u s) v.2.2⟩

theorem distinct (f : X → K) (l : List X) : (pack f l).Nodup := by
  induction l with
  | nil => simp [pack]
  | cons a l ih =>
    simp only [pack]
    split
    · exact ih
    next z => exact List.nodup_cons.mpr ⟨z,ih⟩

def Budget (src : Cap X) (dst : Cap K) (f : X → K) :=
  ∀ l, Fits src l → Fits dst (pack f l)

def Preserves (E : Type) (src : Cap X) (dst : Cap K) (f : X → K) :=
  ∀ t : List (Event X E), Plan src [] t → Plan dst [] (t.map (Cache.encode f))

#print axioms weight
#print axioms shrink
#print axioms distinct
end Residence
end Cache
