import DeepDistance
namespace Envelope
namespace HistoryDeep
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryLong
variable {on detour : Bool}

structure Far (H : Row) (a d : Nat) : Prop where
  high : ∀ x n, H x a n → d<n
  low : ∀ c, c≠a → ∀ x n, H x c n → n=0

structure Move (H G : Row) (a : Nat) : Prop where
  send : ∀ x c n, H x c n → ∃ m, G x c m ∧ (c≠a → m=n)

theorem walk (h : Move H G a) (p : Path E H x y n) :
    ∃ m, Path E G x y m ∧ (y≠a → m=n) := by
  induction p with
  | old p =>
    obtain ⟨_,t,e⟩ := h.send _ _ _ p
    exact ⟨_,.old t,e⟩
  | self f => exact ⟨_,.self f,fun _ => rfl⟩
  | step f z _ ih =>
    obtain ⟨_,p,e⟩ := ih
    exact ⟨_,.step f z p,fun u => congrArg Nat.succ (e u)⟩

theorem cost (h : Move H G a) (p : Sum (Path E H) w c n) :
    ∃ m, Sum (Path E G) w c m ∧ (c≠a → m=n) := by
  induction w generalizing n with
  | nil => exact ⟨_,p,fun _ => rfl⟩
  | cons x w ih =>
    obtain ⟨i,j,y,z,rfl⟩ := p
    obtain ⟨k,u,h⟩ := walk h y
    obtain ⟨m,v,g⟩ := ih z
    exact ⟨k+m,⟨k,m,u,v,rfl⟩,fun t => by rw [h t,g t]⟩

theorem high (s : Separate I H E) (f : ¬E.fresh a) (h : Far H a d)
    (p : Sum (Path E H) w a n) : w.length*(d+1)≤n := by
  induction w generalizing n with
  | nil => simp
  | cons x w ih =>
    obtain ⟨i,j,y,z,rfl⟩ := p
    obtain ⟨_,_,_,_,_,b,rfl⟩ := splitPath s f y
    rw [List.length_cons,Nat.succ_mul]
    have := h.high _ _ b
    have := ih z
    omega

#print axioms walk
#print axioms cost
#print axioms high
end HistoryDeep
end Envelope
