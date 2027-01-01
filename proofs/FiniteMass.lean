import FiniteSample
namespace Envelope
namespace HistoryFinite
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis Transcript

def Short (P : Policy) (B : Nat) := ∀ w, P w → Mixed w →
  ∃ v : Word, 0<v.length ∧ v.length≤B ∧ Ratio v w

def Bounded (P : Policy) := ∃ B, Short P B

def span : List Word → Nat
  | [] => 0
  | w::S => max w.length (span S)

theorem leSpan (t : w∈S) : w.length≤span S := by
  induction S with
  | nil => simp at t
  | cons v S ih =>
    rw [span]
    rcases List.mem_cons.mp t with rfl|p
    · exact Nat.le_max_left _ _
    exact Nat.le_trans (ih p) (Nat.le_max_right _ _)

theorem faceLe (t : Face w u) : u.length≤w.length := by
  rcases t with rfl|⟨f,rfl⟩
  · exact Nat.le_refl _
  exact Nat.le_trans (List.length_filter_le _ _) (MaxKey.dedupSub _).length_le

theorem shortOfList (d : Implies (listed S) P) : Short P (span S) := by
  intro w p m
  obtain ⟨v,q,u,b,h,f,e⟩ := rawLaw.mp (unitLaw.mp d) w p m
  refine ⟨u.map f,?_,?_,e⟩
  · simpa using positive h
  rw [List.length_map]
  exact Nat.le_trans (faceLe b) (leSpan q)

def encode (w : Word) := w.map (fun x => w.idxOf x)
def decode (w : Word) (i : Nat) := w[i]?.getD 0

theorem restore (w : Word) : (encode w).map (decode w)=w := by
  rw [encode,List.map_map]
  calc
    _ = w.map id := List.map_congr_left fun x p => by
      have a := List.idxOf_lt_length_iff.mpr p
      simp [decode,List.getElem?_eq_getElem a,List.getElem_idxOf]
    _ = _ := List.map_id w

theorem small (p : x∈encode v) : x<v.length := by
  obtain ⟨j,t,rfl⟩ := List.mem_map.mp p
  exact List.idxOf_lt_length_iff.mpr t

#print axioms shortOfList
#print axioms restore
#print axioms small
end HistoryFinite
end Envelope
