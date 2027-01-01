import KeepCost
namespace Envelope
namespace KeepTrial
open RankedFork AuditWalk Leaves ForkPlan EmitGraph Transcript
variable {ids xs : Word} {es ds gs : Edges} {a b i j x y c n m B d k e T U : Nat}

variable {store : Store} {mask : List Bool}

def replay (ids : Word) (B : Nat) (xs : Word) (e : Nat) (store : Store) (es : Edges)
    (mask : List Bool) := accumulate store (program ids B xs e (startAt es B)) es mask

theorem complete (d : Domain ids B xs) (c : Good ids B store) (a : i∈xs)
    (p : InClass ids B i es) (r : mask.count true≤e) :
    let out := replay ids B xs e store es mask
    out.1.1=i ∧ out.1.2.length≤OrderedDepth.trials ids xs e ∧
    Spaced (startAt es B) out.1.2 ∧ expose ids out.2=expose ids es := by
  obtain ⟨h,m,l,g,_⟩ := d
  obtain ⟨u,b,f⟩ := location (es:=es) h
  have z := (prepare h (l i a) u f b).mp p
  have s := (runLaw h m l g e (startAt es B)).1
  rw [Nat.max_eq_right u] at s
  have t := trace (mask:=mask) h (l i a) z s c
  have q := inspectLaw (T:=startAt es B) h m l g a r
  dsimp only [replay]
  rw [t.1]
  rw [Nat.max_eq_right u] at q
  exact ⟨q.1,q.2.1,q.2.2,t.2.1⟩

def identify (ids : Word) (B : Nat) (xs : Word) (e : Nat) (store : Store) (es : Edges)
    (mask : List Bool) : Option Nat :=
  if ready ids B xs then
    let guess := (replay ids B xs e store es mask).1.1
    if guess∈xs ∧ (WalkLayers.compare es (graph ids B guess) ids).isNone=true
    then some guess else none
  else none

theorem validate :
    identify ids B xs e store es mask=some i ↔
      Domain ids B xs ∧ (replay ids B xs e store es mask).1.1=i ∧ i∈xs ∧ InClass ids B i es := by
  simp [identify,readyLaw,InClass,WalkLayers.equivalent]
  grind

theorem exactClass (c : Good ids B store) (r : mask.count true≤e) :
    identify ids B xs e store es mask=some i ↔ Domain ids B xs ∧ i∈xs ∧ InClass ids B i es := by
  rw [validate]
  exact ⟨fun v => ⟨v.1,v.2.2⟩,fun v =>
    ⟨v.1,(complete v.1 c v.2.1 v.2.2 r).1,v.2⟩⟩

theorem exclusive (d : Domain ids B xs) (x : i∈xs) (y : j∈xs)
    (a : InClass ids B i es) (b : InClass ids B j es) : i=j := by
  have z := (complete d commitGood x a (mask:=[]) (e:=0) (by simp)).1
  exact z.symm.trans (complete d commitGood y b (mask:=[]) (e:=0) (by simp)).1

#print axioms complete
#print axioms validate
#print axioms exactClass
#print axioms exclusive
end KeepTrial
end Envelope
