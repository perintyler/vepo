import OldPadOrder
namespace Envelope
namespace HistoryOldPadding
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistoryMany HistoryLine
variable {F f : Nat → Nat} {A C D : Word}

theorem costs (h : Bound I H B) (s : Separate I H E)
    (l : Linked E b A) (f : ∀ j∈A, B≤j) (p : I b) (o : Over I v) (m : 0<v.length) :
    Sum (Path E H) (A.headD b::v) c n ↔ ∃ k, Sum H (b::v) c k ∧ n=k+A.length := by
  by_cases t : c<B
  · have z : c∉A := fun y => Nat.not_le_of_gt t (f c y)
    simp only [Sum,HistoryLine.toOld s p l z,HistoryZero.sums s o]
    constructor
    · rintro ⟨_,u,⟨i,g,rfl⟩,j,rfl⟩
      exact ⟨i+u,⟨_,_,g,j,rfl⟩,by omega⟩
    rintro ⟨_,⟨i,u,g,j,rfl⟩,rfl⟩
    exact ⟨i+A.length,u,⟨_,g,rfl⟩,j,by omega⟩
  have bad : ∀ k, ¬Sum H v c k := by
    intro k u
    obtain ⟨x,y⟩ := List.exists_mem_of_ne_nil v (List.ne_nil_of_length_pos m)
    obtain ⟨_,r⟩ := Arms.reachable u y
    exact t (h.row _ _ _ r).2
  simp [Sum,HistoryZero.sums s o,bad]

theorem lift (h : Bound I H B) (r : UnitRows I H) (s : Separate I H E)
    (l : Linked E b A) (n : A.Nodup) (f : ∀ j∈A, B≤j) (o : Over I w)
    (q : maxima H w=b::v) (m : 0<v.length) :
    Picks (Path E H) (maxima (Path E H) (A++w)) c ↔ Picks H (maxima H w) c := by
  have p := o b (included (H:=H) (by rw [q];simp))
  have t : Over I v := fun _ a => o _ (included (H:=H) (by rw [q];exact List.mem_cons_of_mem _ a))
  rw [permPicks (survivors h r s l n f o q),q]
  exact HistoryAcyclic.offset (u:=A.headD b::v) (v:=b::v) rfl
    (fun _ _ => costs h s l f p t m)

#print axioms costs
#print axioms lift
end HistoryOldPadding
end Envelope
