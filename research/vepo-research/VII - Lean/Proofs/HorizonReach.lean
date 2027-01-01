import HorizonCore
namespace Envelope
namespace HistoryHorizon
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry
variable {on detour : Bool}

theorem testMark {others : Word} (h : Bound I H B) (z : a≠b)
    (u : x∈w) (v : y∈w) (e : x≠y) :
    b∈maxima (Path (pad others B) H) (w.map (HistoryZero.name B x y a b)) ↔ ¬Reach H a b := by
  classical
  simp only [maxima,List.mem_filter,List.mem_eraseDups,decide_eq_true_eq]
  constructor
  · rintro ⟨_,t⟩ ⟨_,r⟩
    have s := t _ (List.mem_map_of_mem u)
    rw [HistoryZero.name,ite_eq_left rfl] at s
    exact s z ⟨_,.old r⟩
  intro n
  refine ⟨List.mem_map.mpr ⟨y,v,by simp [HistoryZero.name,Ne.symm e]⟩,?_⟩
  rintro i t d r
  obtain ⟨j,_,rfl⟩ := List.mem_map.mp t
  obtain ⟨_,l⟩ := only (E:=pad others B) (by intro _ _;simp [pad]) d r
  have g := h.visible _ (h.row _ _ _ l).1
  unfold HistoryZero.name at l g d
  split at l
  · exact n ⟨_,l⟩
  next c =>
    split at l
    · next a => rw [ite_eq_right c,ite_eq_left a] at d;exact d rfl
    next a => rw [ite_eq_right c,ite_eq_right a] at g;omega

theorem detect (h : Bound I H B) (g : Bound I G B)
    (m : Mixed w) (l' : width w≤d+2) (s : Limited d n I H G w) : Off I H G := by
  obtain ⟨x,u,y,v,e⟩ := m
  intro a b p q z
  have l := h.visible _ p
  have r := h.visible _ q
  let others := (w.eraseDups.erase x).erase y
  have f : Fits d (pad others B).fresh := by
    refine ⟨others.map (B+·),?_,?_⟩
    · have hy := (List.mem_erase_of_ne (Ne.symm e)).mpr (List.mem_eraseDups.mpr v)
      rw [List.length_map,show others=(w.eraseDups.erase x).erase y by rfl,
        List.length_erase_of_mem hy,List.length_erase_of_mem (List.mem_eraseDups.mpr u)]
      unfold width at l'
      omega
    rintro _ ⟨i,t,rfl⟩
    exact List.mem_map_of_mem t
  have t := (s (pad others B) HistoryZero.legal (HistoryZero.sep h) (HistoryZero.sep g)
    (fun _ _ => Nat.zero_le _) f (HistoryZero.name B x y a b) ?_ ?_).1
  · have d := testMark (others:=others) h z u v e
    rw [t,testMark (others:=others) g z u v e] at d
    exact ⟨fun q => Classical.byContradiction fun b => d.mp b q,
      fun q => Classical.byContradiction fun b => d.mpr b q⟩
  · intro i _ j _ y
    unfold HistoryZero.name at y
    repeat' first | split at y | omega
  intro i b
  obtain ⟨j,t,rfl⟩ := List.mem_map.mp b
  unfold HistoryZero.name
  split
  · exact .inl p
  split
  · exact .inl q
  exact .inr ⟨j,(List.mem_erase_of_ne (by assumption)).mpr
    ((List.mem_erase_of_ne (by assumption)).mpr (List.mem_eraseDups.mpr t)),rfl⟩

#print axioms testMark
#print axioms detect
end HistoryHorizon
end Envelope
