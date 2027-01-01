import PairedLaw
namespace Envelope
namespace HistoryPaired
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry
variable {F f D : Nat → Nat} {C lo hi fuel e : Nat} {reply : Nat → Bool} {U : Extension}

abbrev Replies := Nat → Nat → Nat → Nat → Bool

def Has (C : Nat) (I : Nat → Prop) (H : Row) (B : Nat) (r : Replies) :=
  ∀ x y c, I x → I y → c≠x → Picks H [x,y] c → Recorded H B x y c C (r x y c)

def SamePrice (C : Nat) (I : Nat → Prop) (H : Row) (r s : Replies) :=
  ∀ x y c, I x → I y → c≠x → Picks H [x,y] c →
    readout (both (r x y c) (s x y c)) (HistoryPaired.check C x y c)=true

variable {r s : Replies}

theorem checkPrice (h : Bound I H B) (g : Bound I G B) (u : UnitRows I H) (v : UnitRows I G)
    (l : Ceiling C I H) (a : Ceiling C I G) (f : Has C I H B r) (d : Has C I G B s)
    (o : SamePrice C I H r s) (p : I x) (q : I y) (b : Best H [x,y] c n)
    (b' : Best G [x,y] c t) (z : c≠x) : n=t := by
  have m : Picks H [x,y] c := ⟨by simp,n,b⟩
  have k : Known C I B x y c H n (r x y c) := ⟨h,u,l,p,q,z,b,f x y c p q z m⟩
  have j : Known C I B x y c G t (s x y c) := ⟨g,v,a,p,q,z,b',d x y c p q z ⟨by simp,t,b'⟩⟩
  exact of_decide_eq_true ((HistoryPaired.run k j).1.symm.trans (o x y c p q z m))

theorem recover (h : Bound I H B) (g : Bound I G B) (u : UnitRows I H) (v : UnitRows I G)
    (l : Ceiling C I H) (a : Ceiling C I G) (f : Has C I H B r) (d : Has C I G B s)
    (o : SamePrice C I H r s) (p : I x) (q : I y) (b : Best H [x,y] c n)
    (b' : Best G [x,y] c t) : n=t := by
  by_cases z : c=x
  · by_cases w : c=y
    · subst x y
      exact (unique b (HistoryPairProbe.self u p)).2.trans
        (unique (HistoryPairProbe.self v p) b').2
    exact checkPrice h g u v l a f d o q p (HistoryPairProbe.reverse b)
      (HistoryPairProbe.reverse b') w
  exact checkPrice h g u v l a f d o p q b b' z

#print axioms checkPrice
#print axioms recover
end HistoryPaired
end Envelope
