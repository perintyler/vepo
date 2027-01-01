import HorizonCheck
namespace Envelope
namespace HistoryLong
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon
variable {on detour : Bool}

def chain (k : Nat) : Row := fun x y n =>
  Visible x ∧ ((x=y ∧ n=0) ∨ (x=0 ∧ y=1 ∧ n=k))

theorem bound (k : Nat) : Bound Visible (chain k) 2 := by
  refine ⟨fun _ t => t,?_⟩
  rintro x y n ⟨u,t⟩
  exact ⟨u,by unfold Visible at u;omega⟩

theorem unit (p : 0<k) : UnitRows Visible (chain k) :=
  ⟨fun _ t => ⟨t,.inl ⟨rfl,rfl⟩⟩,by simp [chain,show 0≠k by omega]⟩

theorem short (q : Legal Visible E) (s : Separate Visible (chain k) E)
    (p : Path E (chain k) x c n) (e : c≠1) (t : Fits d E.fresh) : n≤d := by
  obtain ⟨_,rank,g⟩ := q
  obtain ⟨u,l,r⟩ := t
  suffices h : ∀ ids : Word,
      (E.fresh x → ∀ i, E.fresh i → rank i≤rank x → i∈ids) → n≤ids.length from
    Nat.le_trans (h u (fun _ i f _ => r i f)) l
  induction p with
  | old p =>
    intro ids _
    rcases p.2 with ⟨_,rfl⟩|⟨_,b,_⟩
    · exact Nat.zero_le _
    exact (e b).elim
  | self _ => exact fun _ _ => Nat.zero_le _
  | @step x y c n f z _ ih =>
    intro ids o
    have a := o f x f (Nat.le_refl _)
    have j := List.length_pos_of_mem a
    have b : n≤(ids.erase x).length := by
      apply ih e
      intro v i u l
      have h := (g _ f _ z).resolve_left (fun t => s.1 y t v)
      have lt := Nat.lt_of_le_of_lt l h.2
      exact (List.mem_erase_of_ne (fun q => Nat.ne_of_lt lt (congrArg rank q))).mpr
        (o f _ u (Nat.le_of_lt lt))
    rw [List.length_erase_of_mem a] at b
    omega

#print axioms bound
#print axioms unit
#print axioms short
end HistoryLong
end Envelope
