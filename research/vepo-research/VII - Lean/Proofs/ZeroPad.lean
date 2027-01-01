import ZeroCore
namespace Envelope
namespace HistoryZero
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin

def pad (w : Word) (B : Nat) : Extension where
  fresh z := ∃ i∈w, z=B+i
  parents _ := []

def name (B x y a b i : Nat) := if i=x then a else if i=y then b else B+i

theorem legal : Legal I (pad w B) := by
  refine ⟨⟨B+w.sum+1,?_⟩,id,fun _ _ _ p => by simp [pad] at p⟩
  rintro _ ⟨i,t,rfl⟩
  have := HistoryShape.limit t
  omega

theorem sep (h : Bound I H B) : Separate I H (pad w B) :=
  Leaves.sep h (by rintro _ ⟨i,_,rfl⟩;omega)

theorem marked (h : Bound I H B) (z : a≠b)
    (u : x∈w) (v : y∈w) (e : x≠y) :
    b∈maxima (Path (pad w B) H) (w.map (name B x y a b)) ↔ ¬Reach H a b := by
  classical
  simp only [maxima,List.mem_filter,List.mem_eraseDups,decide_eq_true_eq]
  constructor
  · rintro ⟨_,t⟩ ⟨_,r⟩
    have s := t _ (List.mem_map_of_mem u)
    rw [name,ite_eq_left rfl] at s
    exact s z ⟨_,.old r⟩
  intro n
  refine ⟨List.mem_map.mpr ⟨y,v,by simp [name,Ne.symm e]⟩,?_⟩
  rintro i t d r
  obtain ⟨j,_,rfl⟩ := List.mem_map.mp t
  obtain ⟨_,l⟩ := only (E:=pad w B) (by intro _ _;simp [pad]) d r
  have g := h.visible _ (h.row _ _ _ l).1
  unfold name at l g d
  split at l
  · exact n ⟨_,l⟩
  next c =>
    split at l
    · next a => rw [ite_eq_right c,ite_eq_left a] at d;exact d rfl
    next a => rw [ite_eq_right c,ite_eq_right a] at g;omega

theorem reach (h : Bound I H B) (g : Bound I G B)
    (m : Mixed w) (s : AtMost 0 I H G w) : Off I H G := by
  obtain ⟨x,u,y,v,e⟩ := m
  intro a b p q z
  have l := h.visible _ p
  have r := h.visible _ q
  have t := (s (pad w B) legal (sep h) (sep g) (fun _ _ => Nat.le_refl _) (name B x y a b) ?_ ?_).1
  · have d := marked h z u v e
    rw [t,marked g z u v e] at d
    exact ⟨fun q => Classical.byContradiction fun b => d.mp b q,
      fun q => Classical.byContradiction fun b => d.mpr b q⟩
  · intro i _ j _ y
    unfold name at y
    repeat' first | split at y | omega
  intro i b
  obtain ⟨j,t,rfl⟩ := List.mem_map.mp b
  unfold name
  split
  · exact .inl p
  split
  · exact .inl q
  exact .inr ⟨j,t,rfl⟩

#print axioms legal
#print axioms sep
#print axioms marked
#print axioms reach
end HistoryZero
end Envelope
