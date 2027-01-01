import LongTransfer
namespace Envelope
namespace HistoryDeep
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryLong
variable {on detour : Bool}

theorem short (q : Legal I E) (s : Separate I H E)
    (p : Path E H x c n) (z : ∀ i m, H i c m → m=0) (t : Fits d E.fresh) : n≤d := by
  obtain ⟨_,rank,g⟩ := q
  obtain ⟨u,l,r⟩ := t
  suffices h : ∀ ids : Word,
      (E.fresh x → ∀ i, E.fresh i → rank i≤rank x → i∈ids) → n≤ids.length from
    Nat.le_trans (h u (fun _ i f _ => r i f)) l
  induction p with
  | old p =>
    intro ids _
    rw [z _ _ p]
    exact Nat.zero_le _
  | self _ => exact fun _ _ => Nat.zero_le _
  | @step x y c n f par _ ih =>
    intro ids o
    have a := o f x f (Nat.le_refl _)
    have j := List.length_pos_of_mem a
    have b : n≤(ids.erase x).length := by
      apply ih z
      intro v i u l
      have h := (g _ f _ par).resolve_left (fun t => s.1 y t v)
      have lt := Nat.lt_of_le_of_lt l h.2
      exact (List.mem_erase_of_ne (fun q => Nat.ne_of_lt lt (congrArg rank q))).mpr
        (o f _ u (Nat.le_of_lt lt))
    rw [List.length_erase_of_mem a] at b
    omega


theorem small (q : Legal I E) (s : Separate I H E)
    (p : Sum (Path E H) w c n) (z : ∀ i m, H i c m → m=0) (t : Fits d E.fresh) :
    n≤w.length*d := by
  induction w generalizing n with
  | nil => simpa [Sum] using p
  | cons x w ih =>
    obtain ⟨a,b,f,r,rfl⟩ := p
    rw [List.length_cons,Nat.succ_mul,Nat.add_comm a]
    exact Nat.add_le_add (ih r) (HistoryDeep.short q s f z t)

#print axioms short
#print axioms small
end HistoryDeep
end Envelope
