import DeepAll
namespace Envelope
namespace HistoryDeep
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryLong
variable {on detour : Bool}

def fork (k j : Nat) : Row := fun x c n =>
  Visible x ∧ ((c=x ∧ n=0) ∨ (c=2 ∧ n=if x=0 then k else j))

theorem bound (k j : Nat) : Bound Visible (fork k j) 3 := by
  constructor <;> simp only [fork,Visible] <;> intros <;> omega

theorem unit (l : 0<k) (b : 0<j) : UnitRows Visible (fork k j) := by
  refine ⟨fun _ t => ⟨t,.inl ⟨rfl,rfl⟩⟩,?_⟩
  rintro x c ⟨_,⟨e,_⟩|⟨_,h⟩⟩
  · exact e.symm
  split at h <;> omega

theorem far (l : d<k) (b : d<j) : Far (fork k j) 2 d := by
  constructor
  · rintro x n ⟨a,⟨e,_⟩|⟨_,rfl⟩⟩
    · unfold Visible at a;omega
    split <;> assumption
  rintro c e x n ⟨_,⟨_,t⟩|⟨t,_⟩⟩
  · exact t
  exact (e t).elim

theorem move : Move (fork i j) (fork k m) 2 := by
  constructor
  rintro x c n ⟨a,t|⟨rfl,_⟩⟩
  · exact ⟨_,⟨a,.inl t⟩,fun _ => rfl⟩
  exact ⟨_,⟨a,.inr ⟨rfl,rfl⟩⟩,fun e => (e rfl).elim⟩

theorem hidden (a : d<i) (b : d<j) (c : d<k) (e : d<m) :
    Limited d n Visible (fork i j) (fork k m) w := by
  intro E q s r _ t F _ _
  have f := (s.2 0 2 i ⟨by simp [Visible],.inr ⟨rfl,rfl⟩⟩).2
  exact HistoryDeep.all q s r t f (far a b) (far c e) HistoryDeep.move HistoryDeep.move _

theorem pair (k j : Nat) : Best (fork k j) [0,1] 2 (k+j) := by
  refine ⟨⟨k,j,by simp [fork,Visible],⟨j,0,by simp [fork,Visible],rfl,by simp⟩,rfl⟩,?_⟩
  rintro i m ⟨_,_,p,⟨_,_,q,t,rfl⟩,rfl⟩
  simp [Sum,fork] at p q t
  unfold Before
  omega

#print axioms bound
#print axioms unit
#print axioms far
#print axioms move
#print axioms hidden
#print axioms pair
end HistoryDeep
end Envelope
