import JoinAfter
namespace Envelope
namespace HistoryJoin
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule

variable {F D : Nat → Nat}

theorem noSpare (w : Word) (B k : Nat) : spare w w B k=[] := by
  apply List.eq_nil_iff_forall_not_mem.mpr
  intro x p
  obtain ⟨_,t,u,_⟩ := spareMem.mp p
  exact u t

theorem binary : Prune.Narrow (wire v v B k a F D) 2 := by
  rintro x (⟨_,z⟩|⟨i,p,rfl⟩)
  · simp only [wire,rails,ite_eq_left z]
    split <;> simp
  rw [connect,ite_eq_left p,noSpare]
  simp

theorem compare (h : Bound I H B) (g : Bound I G B) (l : v.sum<B)
    (r : AtMost 2 I H G w) (j : Face w v) (o : Over I (v.map F))
    (p : y∈v) (z : y≠a) (t : a∈v) (b : c<B) :
    (∃ n, Best H (v.map F) c n ∧ n≤total k D v) ↔
    (∃ n, Best G (v.map F) c n ∧ n≤total k D v) := by
  rw [← cost h l (List.Subset.refl _) o p z t b,← cost g l (List.Subset.refl _) o p z t b]
  exact face (by decide) h g r (lawfulWire o) (wireSep h) (wireSep g) binary j
    ⟨y,p,a,t,z⟩ (tip B k) (visibleTip v B k) c

theorem lower (h : Bound I H B) (g : Bound I G B) (r : AtMost 2 I H G w)
    (j : Face w v) (m : Mixed v) (o : Over I (v.map F)) (q : Best H (v.map F) c n) :
    ∃ t, Best G (v.map F) c t ∧ t≤n := by
  obtain ⟨y,p,a,t,z⟩ := m
  let T := B+v.sum+1
  have u : B≤T := by unfold T;omega
  have l : v.sum<T := by unfold T;omega
  obtain ⟨_,b⟩ := Copies.common q.1 _ (List.mem_map_of_mem p)
  have d := ((raiseBound h u).row _ _ _ b).2
  let D := fun i => Copies.dist H (F i) c
  have e := compare (k:=n) (D:=D) (raiseBound h u) (raiseBound g u) l r j o p z t d
  have a : total n D v=n := by
    have f := matchTotal q
    simp only [total,List.map_map] at f
    exact f
  rw [a] at e
  exact e.mp ⟨n,q,Nat.le_refl _⟩

#print axioms noSpare
#print axioms binary
#print axioms compare
#print axioms lower
end HistoryJoin
end Envelope
