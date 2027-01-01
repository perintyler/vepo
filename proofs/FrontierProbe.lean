import FrontierCriterion
namespace Envelope
namespace HistoryFrontier
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses HistoryUnknown HistoryReachFree HistoryClosed HistoryEdgeCount HistoryShortcuts HistoryTwoParents HistoryReference HistoryPeak HistoryTerminal
variable {F r : Nat → Nat} {A D : Nat → Nat → Prop} {f g : Reader} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

structure Request where
  head : Nat
  tail : Word
  result : Option (Nat × Nat)

inductive Action where
  | absent
  | yes (s c : Nat)
  | no (s c : Nat)
  deriving Repr, DecidableEq

def steps : Option (Nat × Nat) → List Action
  | none => [.absent]
  | some (c,0) => [.yes 0 c]
  | some (c,n+1) => [.yes (n+1) c,.no n c]

def Faithful (H : Row) (a : Nat) (w : Word) : Option (Nat × Nat) → Prop
  | none => ¬ ∃ c, Picks H (a::w) c
  | some (c,n) => Best H (a::w) c n

def ValidRequest (I : Nat → Prop) (H : Row) (q : Request) :=
  I q.head ∧ Over I q.tail ∧ q.tail≠[] ∧ Faithful H q.head q.tail q.result

def Wins (I : Nat → Prop) (B : Nat) (G : Row) (a : Nat) (w : Word) (s c : Nat) :=
  Picks (Path (Envelope.probe I B s a) G) (Envelope.test B s w) c

def Pass (I : Nat → Prop) (B : Nat) (G : Row) (a : Nat) (w : Word) : Action → Prop
  | .absent => ¬ ∃ c, Picks G (a::w) c
  | .yes s c => Wins I B G a w s c
  | .no s c => ¬ Wins I B G a w s c

def Accept (I : Nat → Prop) (B : Nat) (G : Row) (q : Request) :=
  ∀ u∈steps q.result, Pass I B G q.head q.tail u

theorem size (q : Request) : (steps q.result).length≤2 := by
  rcases q.result with _|⟨c,_|n⟩ <;> simp [steps]

theorem allowed (g : Bound I G B) (p : I a) (o : Over I w) (s : Nat) :
    Legal I (Envelope.probe I B s a) ∧ Separate I G (Envelope.probe I B s a) ∧
    Over (fun x => I x ∨ (Envelope.probe I B s a).fresh x) (Envelope.test B s w) := by
  refine ⟨lawful g p,apart g,?_⟩
  intro z m
  right
  simp only [Envelope.test,List.mem_cons,List.mem_map] at m
  rcases m with rfl|⟨y,my,rfl⟩
  · exact Or.inl (by omega)
  exact Or.inr ⟨y,o _ my,rfl⟩

theorem verify (g : Bound I G B) (p : I a) (o : Over I w) (e : w≠[]) (l : c<B) :
    (∀ u∈steps (some (c,n)), Pass I B G a w u) ↔ Best G (a::w) c n := by
  have z := fun s => Envelope.threshold g p o e l (s:=s)
  cases n with
  | zero =>
    simp only [steps,List.forall_mem_singleton,Pass,Wins,z]
    simp
  | succ n =>
    rw [steps,List.forall_mem_cons,List.forall_mem_singleton]
    simp only [Pass,Wins,z]
    constructor
    · rintro ⟨⟨j,b,t⟩,m⟩
      have : ¬j≤n := fun h => m ⟨j,b,h⟩
      rwa [show n+1=j by omega]
    intro b
    refine ⟨⟨_,b,Nat.le_refl _⟩,?_⟩
    rintro ⟨k,v,t⟩
    have := (Envelope.unique b v).2
    omega

#print axioms size
#print axioms allowed
#print axioms verify
end HistoryFrontier
end Envelope
