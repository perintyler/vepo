import LineRoute
namespace Envelope
namespace HistoryLine
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule

variable {F : Nat → Nat}

def stem (w v : Word) (B a i : Nat) :=
  if i=a then spare w v B 0 else []

def line (w v : Word) (B a : Nat) (F : Nat → Nat) : Extension where
  fresh z := ∃ i∈w, z=tip B 0 i
  parents z :=
    let i := z-(B+1)
    [if z∈spare w v B 0 then parent (F a) z (spare w v B 0)
     else (stem w v B a i).headD (F i)]

theorem unary (z : Nat) : ((line w v B a F).parents z).length=1 := rfl

theorem sep (h : Bound I H B) : Separate I H (line w v B a F) :=
  Leaves.sep h (by rintro _ ⟨i,_,rfl⟩;unfold tip;omega)

theorem parents (p : i∈v) : (line w v B a F).parents (tip B 0 i)=
    [(stem w v B a i).headD (F i)] := by
  have z : tip B 0 i-(B+1)=i := by unfold tip;omega
  simp only [line,ite_eq_right (HistoryShape.kept p),z]

theorem spares : Linked (line w v B a F) (F a) (spare w v B 0) := by
  apply build (spareDistinct ..)
  intro i p
  obtain ⟨x,h,_,rfl⟩ := spareMem.mp p
  exact ⟨⟨x,h,rfl⟩,by simp only [line,ite_eq_left p]⟩

theorem start (s : v⊆w) (p : i∈v) :
    Linked (line w v B a F) (F i) (tip B 0 i::stem w v B a i) := by
  refine ⟨⟨i,s p,rfl⟩,parents p,?_⟩
  unfold stem
  split
  · next e => subst i;exact spares
  trivial

theorem inStem (p : i∈v) (h : Bound I H B) (s : v⊆w) (o : Over I (v.map F))
    (q : Path (line w v B a F) H (tip B 0 i) c n) (l : B≤c) :
    c=tip B 0 i ∨ (i=a ∧ c∈spare w v B 0) := by
  have r := highEnd h (sep h) (o _ (List.mem_map_of_mem p)) (start s p) q l
  simp only [List.mem_cons,stem] at r
  split at r
  · next e => exact r.imp_right (fun b => ⟨e,b⟩)
  simp at r
  exact .inl r

#print axioms unary
#print axioms sep
#print axioms parents
#print axioms spares
#print axioms start
#print axioms inStem
end HistoryLine
end Envelope
