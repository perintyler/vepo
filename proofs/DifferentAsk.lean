import DifferentLower
namespace Envelope
namespace HistoryDifferent
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses
variable {F f D : Nat → Nat} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

variable {o : Nat} {f g : Nat → Bool} {s : Plan} {r : Bool}

def mirror : Plan → Plan
  | .stop b => .stop b
  | .ask q next => .ask q.swap (fun a => mirror (next a.swap))

theorem reverseOK (p : OK C f g r s k) : OK C g f r (mirror s) k := by
  induction s generalizing k with
  | stop b => exact p
  | ask q next ih =>
    obtain ⟨x,y⟩ := q
    cases k with
    | zero => exact False.elim (show False from p)
    | succ k => exact ⟨p.2.1,p.1,ih _ p.2.2⟩

def width (C o x : Nat) := max 1 (min (2*C+1) (x+o))

def decode (C x : Nat) (v : Bool) := if 2*C<x then true else if x=0 then false else v

def Reads (C o i : Nat) (f : Nat → Bool) :=
  ∀ x, decode C x (f (width C o x))=decide (i<x)

theorem recorded {f : Nat → Bool} (p : Known C I B x y c H i f) :
    Reads C (HistoryPairRead.offset x c) i f := by
  obtain ⟨h,u,a,l,t,z,b,r⟩ := p
  have w := (HistoryPairRead.range u l t z b a).2
  unfold HistoryPairRead.top at w
  have g : i≤2*C := by split at w <;> omega
  intro q
  have o : HistoryPairRead.offset x c≤1 := by unfold HistoryPairRead.offset;split <;> omega
  unfold decode
  split
  · simp [show i<q by omega]
  split
  · simp_all only [Nat.not_lt_zero,decide_false]
  rw [code h u l t z b r (by unfold width;omega) (by unfold width;omega)]
  unfold HistoryPairRetry.answer width
  apply Bool.eq_iff_iff.mpr
  rw [decide_eq_true_eq,decide_eq_true_eq]
  omega

def query (C o x y : Nat) (next : Bool → Bool → Plan) : Plan :=
  .ask (width C o x,width C o y) fun a => next (decode C x a.1) (decode C y a.2)

theorem askOK {next : Bool → Bool → Plan} (p : Reads C o i f) (q : Reads C o j g)
    (h : OK C f g r (next (decide (i<x)) (decide (j<y))) k) :
    OK C f g r (query C o x y next) (k+1) := by
  refine ⟨by unfold width;omega,by unfold width;omega,?_⟩
  change OK C f g r (next (decode C x (f (width C o x))) (decode C y (g (width C o y)))) k
  rw [p x,q y]
  exact h

#print axioms reverseOK
#print axioms recorded
#print axioms askOK
end HistoryDifferent
end Envelope
