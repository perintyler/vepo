import DualRoot
namespace Envelope
namespace ForkDual
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}

theorem constantSum (p : ∀ x∈u, ∀ n, H x c n ↔ n=k) :
    Sum H u c n ↔ n=u.length*k := by
  induction u generalizing n with
  | nil => simp [Sum]
  | cons x u ih =>
    have f := fun n => ih (n:=n) (fun _ v => p _ (List.mem_cons_of_mem _ v))
    rw [Sum,List.length_cons,Nat.add_mul,Nat.one_mul]
    simp [p _ List.mem_cons_self,f,Nat.add_comm]

theorem rootMid (g : Bound (visible ids) H T) (p : x∈ids) :
    Path (build ids w T) H (mid T x) T n ↔ n=2 := by
  refine ⟨fun s => ?_,fun e => (viaMid g p).mpr (.inr (.inr (.inl ⟨rfl,e⟩)))⟩
  have a := highMid g p (Nat.le_refl _) s
  unfold arm mid at a
  omega

theorem rootTop (g : Bound (visible ids) H T) (m : Many (visible ids)) (v : x∈w) :
    Path (build ids w T) H (top T x) T n ↔ n=3 := by
  rw [viaTop g v,or_iff_right (by unfold top;omega)]
  constructor
  · rintro ⟨_,p,_,_,s,rfl⟩
    rw [(rootMid g p).mp s]
  obtain ⟨y,p,d⟩ := RankedFork.other m x
  exact fun e => ⟨y,p,Ne.symm d,2,(rootMid g p).mpr rfl,e⟩

theorem upperCost (g : Bound (visible ids) H T) (m : Many (visible ids)) :
    Sum (Path (build ids w T) H) (upper w T) T n ↔ n=w.length*3 := by
  rw [constantSum (k:=3) (by
    intro y p j
    obtain ⟨_,u,rfl⟩ := List.mem_map.mp p
    exact rootTop g m u)]
  simp [upper]

theorem rawCost (g : Bound (visible ids) H T) (m : Many (visible ids)) :
    Sum (Path (build ids w T) H) (raw ids w T) T n ↔ n=ids.length*2+w.length*3 := by
  rw [raw,Residual.sumAppend]
  have e : ∀ y∈ids.map (mid T), ∀ k, Path (build ids w T) H y T k ↔ k=2 := by
    intro y p k
    obtain ⟨_,u,rfl⟩ := List.mem_map.mp p
    exact rootMid g u
  simp [constantSum e,upperCost g m]

#print axioms upperCost
#print axioms rawCost
end ForkDual
end Envelope
