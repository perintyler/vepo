import LossFixed
namespace Envelope
namespace ForkLoss
open RankedFork AuditWalk ForkClass ForkHorizon ForkLimited KeepTrial Transcript
variable {ids w hs : Word} {es gs : Edges} {a b x y z c d i B h k m n e : Nat} {tests : List Word}

theorem capacity (s : Domain ids B i h) {jobs : List Word}
    (d : jobs.Pairwise Distinct)
    (v : ∀ j∈jobs, ∃ es, opponent ids B i h es j ∧
      e+1≤gaps (read ids es) (read ids (graph ids B i)) tests) :
    jobs.length*(e+1)≤tests.length := by
  induction jobs generalizing tests with
  | nil => simp
  | cons j js ih =>
    obtain ⟨u,f⟩ := List.pairwise_cons.mp d
    obtain ⟨a,p,b⟩ := v j List.mem_cons_self
    let ref := read ids (graph ids B i)
    let hit := fun w => decide (read ids a w≠ref w)
    have z := ForkLimited.partition hit tests
    have l : e+1≤(tests.filter hit).length := by rw [←List.countP_eq_length_filter];exact b
    have q : ∀ y∈js, ∃ es, opponent ids B i h es y ∧
        e+1≤gaps (read ids es) ref (tests.filter fun w => !hit w) := by
      intro y r
      obtain ⟨es,m,n⟩ := v y (List.mem_cons_of_mem _ r)
      refine ⟨es,m,?_⟩
      unfold gaps
      rw [List.countP_filter]
      apply Nat.le_trans n
      apply Nat.le_of_eq
      apply List.countP_congr
      intro w _
      simp only [hit,ref,Bool.and_eq_true,decide_eq_true_eq,Bool.not_eq_true']
      refine ⟨fun t => ⟨t,?_⟩,And.left⟩
      apply Bool.eq_false_iff.mpr
      intro h
      exact u y r (ForkLimited.conflict (Nat.succ_le_succ s.slots) s.slots
        (p.2.2 w (of_decide_eq_true h)) (m.2.2 w t))
    have := ih f q
    rw [List.length_cons,Nat.succ_mul]
    omega

theorem fixedLower {decode : Tape → Bool} (s : Domain ids B i h)
    (f : Fixed ids B i h e tests decode) :
    size ids i h*(e+1)≤tests.length := by
  rw [←length s]
  apply capacity s (ForkLimited.unique s.clean (Nat.succ_le_succ s.slots))
  intro j m
  obtain ⟨es,p⟩ := adversary s m
  exact ⟨es,p,separate s f p.1 p.2.1⟩

#print axioms capacity
#print axioms fixedLower
end ForkLoss
end Envelope
