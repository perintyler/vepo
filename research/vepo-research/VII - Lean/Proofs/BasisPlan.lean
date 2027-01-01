import BasisTrace
namespace Envelope
namespace HistoryBasis
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {F f D : Nat → Nat} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom Transcript

def checkPair (w : Word) : Policy :=
  let a := w.headD 0
  let graph := fun b => Rewire.row (members w) (CoverDAG.printed w a b)
  Seen (members w) (graph true) (graph false)

theorem query (m : Mixed w) :
    reply checkPair Q w=false ↔ Implies Q (One w) := by
  have t : w.headD 0∈w := by
    cases w with
    | nil => have := HistoryShape.two m;simp at this
    | cons i v => simp
  unfold Implies
  rw [HistoryAtom.probe m t,Bool.eq_false_iff,Ne,yes]
  simp only [checkPair,CoverDAG.printedEq]
  rfl

theorem mixedLaw : 2≤w.eraseDups.length ↔ Mixed w := by
  constructor
  · intro l
    obtain ⟨x,p,y,q,t⟩ := mix (Arms.distinct w) l
    exact ⟨x,List.mem_eraseDups.mp p,y,List.mem_eraseDups.mp q,t⟩
  rintro ⟨x,p,y,q,t⟩
  exact HistoryShape.two ⟨x,List.mem_eraseDups.mpr p,y,List.mem_eraseDups.mpr q,t⟩

def plan : List Word → Tree Word Bool Bool
  | [] => .stop true
  | w::S =>
    if 2≤w.eraseDups.length then .ask w (fun yes => if yes then .stop false else plan S)
    else plan S

theorem short (S : List Word) : Limit checkPair (plan S) S.length := by
  intro Q
  induction S with
  | nil => simp [plan,trace]
  | cons w S ih =>
    rw [plan,List.length_cons]
    split
    · rw [trace,List.length_cons]
      cases r : reply checkPair Q w <;> simp [trace,ih]
    omega

theorem run (Q : Policy) (S : List Word) :
    readout (reply checkPair Q) (plan S)=true ↔ ∀ w∈S, Implies Q (One w) := by
  induction S with
  | nil => simp [plan,readout]
  | cons w S ih =>
    rw [plan,List.forall_mem_cons]
    split
    · rename_i m
      rw [readout,← query (mixedLaw.mp m)]
      cases r : reply checkPair Q w <;> simp [readout,ih]
    rename_i t
    rw [ih]
    exact ⟨fun b => ⟨trivialUnit (fun m => t (mixedLaw.mpr m)),b⟩,And.right⟩

#print axioms query
#print axioms short
#print axioms run
end HistoryBasis
end Envelope
