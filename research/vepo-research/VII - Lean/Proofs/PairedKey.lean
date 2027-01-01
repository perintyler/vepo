import PairedScore
namespace Envelope
namespace HistoryPaired
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry
variable {F f D : Nat → Nat} {C lo hi fuel e : Nat} {reply : Nat → Bool} {U : Extension}

variable {r s : Replies}

theorem key (h : Bound I H B) (g : Bound I G B) (u : UnitRows I H) (v : UnitRows I G)
    (l : Ceiling C I H) (a : Ceiling C I G) (f : Has C I H B r) (d : Has C I G B s) :
    Seen I H G [0,1] ↔ Leaves.ReachEq I H G ∧
      (∀ x y, I x → I y → ∀ c, Picks H [x,y] c ↔ Picks G [x,y] c) ∧ SamePrice C I H r s := by
  have m : Mixed [0,1] := mixedLaw.mp (by decide)
  rw [HistoryShape.law h g m]
  constructor
  · intro z
    have e : ∀ x y, I x → I y → Exact H G [x,y] := by
      intro x y p q
      let F := fun i : Nat => if i=0 then x else y
      have t : [0,1].map F=[x,y] := by simp [F]
      rw [← t]
      exact z.2 _ (.inl rfl) m _ (by rw [t];simp [Over,p,q])
    refine ⟨z.1,?_,?_⟩
    · intro x y p q c
      exact and_congr Iff.rfl (exists_congr (e _ _ p q c))
    rintro x y c p q b ⟨t,n,j⟩
    have j' := (e _ _ p q _ _).mp j
    have i : Known C I B x y c H n (r x y c) :=
      ⟨h,u,l,p,q,b,j,f _ _ _ p q b ⟨t,n,j⟩⟩
    have k : Known C I B x y c G n (s x y c) :=
      ⟨g,v,a,p,q,b,j',d _ _ _ p q b ⟨t,n,j'⟩⟩
    simpa using (HistoryPaired.run i k).1
  rintro ⟨t,b,o⟩
  refine ⟨t,?_⟩
  intro w j z F y c n
  rw [HistoryPairProbe.face j z] at y ⊢
  have p : I (F 0) := y _ (List.mem_map_of_mem (by simp))
  have q : I (F 1) := y _ (List.mem_map_of_mem (by simp))
  constructor
  · intro w
    obtain ⟨_,_,j'⟩ := (b _ _ p q c).mp ⟨by simp,n,w⟩
    exact (HistoryPaired.recover h g u v l a f d o p q w j').symm ▸ j'
  intro w
  obtain ⟨_,_,j'⟩ := (b _ _ p q c).mpr ⟨by simp,n,w⟩
  exact (HistoryPaired.recover h g u v l a f d o p q j' w) ▸ j'

#print axioms key
end HistoryPaired
end Envelope
