import JointColumns
namespace Envelope
namespace JointCost
open QueryDAG Shared
variable {m a b i k : Nat} {R D : Type}
variable (p : Policy m R D)

open Classical in
noncomputable def unionList :=
  (PrivateQuery.labels m).filter (fun i => decide (Mention p i))

theorem listed : i ∈ unionList p ↔ Mention p i := by
  simp only [unionList,List.mem_filter,decide_eq_true_eq,PrivateQuery.listed]
  exact ⟨And.right,fun h => by obtain ⟨r,y⟩ := h;exact ⟨p.privateOnly _ _ y.2,_,y⟩⟩

theorem support : Target.active m (keyAt p) = unionList p := by
  unfold Target.active unionList
  apply List.filter_congr
  intro i _
  apply Bool.eq_iff_iff.mpr
  simp only [decide_eq_true_eq,difference]

noncomputable def price := ((unionList p).length+1)/2

theorem keyPrice (k : Nat) :
    (∃ f, Target.Correct m (keyAt p) f ∧
      ∀ a ≤ m, (Transcript.trace (Target.observe m a) (Target.run f m a)).length ≤ k) ↔
    price p ≤ k := by
  rw [Target.optimum,support,price]

theorem keyAlone (k : Nat) :
    (∃ t : Transcript.Tree Pool.Q Target.Result (Joint.Code Nat R D), ∀ a ≤ m,
      Transcript.readout (Target.observe m a) t=keyAt p a ∧
      (Transcript.trace (Target.observe m a) t).length ≤ k) ↔ price p ≤ k := by
  rw [Target.withoutAdvice,support,price]

theorem rowPrice (k : Nat) :
    (∃ f, Target.Correct m (rowAt p) f ∧
      ∀ a ≤ m, (Transcript.trace (Target.observe m a) (Target.run f m a)).length ≤ k) ↔
    price p ≤ k := by
  have z : Target.active m (rowAt p) = Target.active m (keyAt p) := by
    unfold Target.active
    apply List.filter_congr
    intro i _
    apply Bool.eq_iff_iff.mpr
    simp only [decide_eq_true_eq,Ne,complete]
  rw [Target.optimum,z,support,price]

theorem anyDecoder {K : Type} (f : Target.Plan K)
    (decode : K → R → Answer D)
    (h : ∀ a ≤ m, ∀ r, decode (Transcript.readout (Target.observe m a) (Target.run f m a)) r =
      rowAt p a r) :
    price p ≤ (Transcript.trace (Target.observe m 0) (Target.run f m 0)).length := by
  let F := fun a => Transcript.readout (Target.observe m a) (Target.run f m a)
  have y : Target.Correct m F f := fun _ _ => rfl
  have t : unionList p ⊆ Target.active m F := by
    intro i x
    have r := (listed p).mp x
    obtain ⟨q,g⟩ := r
    have b := p.privateOnly q i g.2
    refine Target.membership.mpr ⟨b,fun e => ?_⟩
    apply (difference p i).mpr ⟨q,g⟩
    apply (complete p _ _).mpr
    funext j
    rw [← h _ b.2,← h 0 (Nat.zero_le _)]
    exact congrArg (fun u => decode u j) e
  have z : (unionList p).Nodup := List.Nodup.sublist List.filter_sublist List.nodup_range'
  have := z.length_le_of_subset t
  have := Target.lowerBound y
  unfold price
  omega

#print axioms keyAlone
#print axioms anyDecoder
end JointCost
end Envelope
