import PlanLaunch
namespace Envelope
namespace KeepTrial
open RankedFork AuditWalk Leaves ForkPlan EmitGraph Transcript
variable {ids xs : Word} {es ds gs : Edges} {a b i j x y c n m B d k e T U : Nat}

def Closed (ids : Word) (es gs : Edges) :=
  ∀ i∈ids, ∀ x n, Walk es i x n → ∀ y, (x,y)∈gs → Walk es i y (n+1)

theorem appendLaw :
    expose ids (es++gs)=expose ids es ↔ Closed ids es gs := by
  constructor
  · intro a i v x n t y p
    have e : expose ids (es++gs) i y (n+1) :=
      ⟨v,.step (Interval.more (fun _ m => List.mem_append_left _ m) t)
        (List.mem_append_right _ p)⟩
    rw [a] at e
    exact e.2
  intro c
  funext i x n
  apply propext
  constructor
  · rintro ⟨v,p⟩
    refine ⟨v,?_⟩
    induction p with
    | start => exact .start
    | step _ m ih =>
      rcases List.mem_append.mp m with t|t
      · exact .step ih t
      exact c i v _ _ ih _ t
  exact fun t => ⟨t.1,Interval.more (fun _ m => List.mem_append_left _ m) t.2⟩

def Between (T U : Nat) (gs : Edges) := ∀ x y, (x,y)∈gs → T≤x ∧ x<U

theorem future (g : Bound (visible ids) (expose ids es) T) (a : Between T U gs) :
    expose ids (es++gs)=expose ids es := by
  rw [appendLaw]
  intro i v x n p y m
  exact ((Nat.not_le_of_gt (g.row i x n ⟨v,p⟩).2) (a x y m).1).elim

theorem retain (g : Isolated es T) (b : T≤U) (a : Between T U gs) :
    Isolated (es++gs) U := by
  intro x y w
  rcases List.mem_append.mp w with p|p
  · exact Nat.lt_of_lt_of_le (g _ _ p) b
  exact (a x y p).2

theorem packetBlock {r : Recipe} (v : ForkPlan.Valid ids B r) :
    Between T (T+7) (edges (emit r T)) := by
  intro a b m
  have f := ((emitted _ _).mp m).1
  simp only [extension,bridge] at f
  have := v.2.2.2.1
  omega

#print axioms appendLaw
#print axioms future
#print axioms packetBlock
end KeepTrial
end Envelope
