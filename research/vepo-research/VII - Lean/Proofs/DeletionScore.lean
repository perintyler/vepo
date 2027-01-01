import DeletionUnary
namespace Envelope
namespace HistoryDeletion
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry
variable {on detour : Bool}

theorem best (t : path true on 0 1 n) (h : ∀ m, path true on 0 1 m → n≤m) :
    Best (path true on) [0,1] 1 n := by
  refine ⟨⟨n,0,t,⟨0,0,⟨by simp [Visible],.self _⟩,rfl,rfl⟩,rfl⟩,?_⟩
  rintro c m ⟨x,y,a,⟨i,j,b,d,rfl⟩,rfl⟩
  obtain ⟨rfl,rfl⟩ := stop b.2
  have := h _ a
  unfold Before
  omega

theorem gap : ¬Exact (path true true) (path true false) [0,1] := by
  intro e
  have h := best (short true) (fun _ t => by have := length t.2;omega)
  have g := best (long false) (fun _ t => by have := length t.2;simp at this;omega)
  exact (by decide : (3:Nat)≠4) (unique ((e _ _).mp h) g).2

theorem binary (m : Mixed w) (b : 2≤n) :
    ¬AtMost n Visible (path true true) (path true false) w := by
  intro t
  have h := cut (box true true)
  have g := cut (box true false)
  have r := (HistoryJoin.complete h g b).mp t
  have p : Mixed [0,1] := mixedLaw.mp (by decide)
  obtain ⟨v,s,y,f,u⟩ := generate (u:=w) (v:=[0,1]) p (by decide)
    (mixedLaw.mpr m) (fun _ => rfl)
  have j := ((HistoryShape.law h g m).mp r).2 v s y
  apply gap
  simpa using transportScores u y p j id (by simp [Over,Visible])

#print axioms best
#print axioms gap
#print axioms binary
end HistoryDeletion
end Envelope
