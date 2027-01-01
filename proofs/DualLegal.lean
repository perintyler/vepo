import DualNodes
namespace Envelope
namespace ForkDual
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}

def rank (T x : Nat) := if x=T then 0 else (x-(T+1))%3+1

theorem ra : rank T (arm T x)=1 := by unfold arm rank;split <;> omega
theorem rm : rank T (mid T x)=2 := by unfold mid rank;split <;> omega
theorem rt : rank T (top T x)=3 := by unfold top rank;split <;> omega

theorem legal : Legal (visible ids) (build ids w T) := by
  refine ⟨⟨(0::nodes ids w T).max (by simp)+1,fun _ e =>
    Nat.lt_succ_of_le (List.le_max_of_mem (List.mem_cons_of_mem _ e))⟩,rank T,?_⟩
  intro x f y e
  rcases parts.mp f with rfl|⟨b,p,rfl⟩|⟨b,p,rfl⟩|⟨b,p,rfl⟩
  · simp [build] at e
  · rw [armRow] at e
    obtain rfl := List.mem_singleton.mp e
    exact .inr ⟨parts.mpr (.inl rfl),by rw [ra];simp [rank]⟩
  · rw [midRow] at e
    simp at e
    rcases e with rfl|rfl
    · exact .inl p
    exact .inr ⟨freshArm p,by rw [ra,rm];decide⟩
  rw [topRow] at e
  obtain ⟨z,d,rfl⟩ := List.mem_map.mp e
  exact .inr ⟨freshMid (List.mem_filter.mp d).1,by rw [rm,rt];decide⟩

theorem over : Over (Vis (visible ids) (build ids w T)) (raw ids w T) :=
  fun _ m => .inr (List.mem_cons_of_mem _ (List.mem_append_right _ m))

theorem fringe (b : Below (visible ids) T) (p : x∈upper w T) :
    Attached.fringe (build ids w T) x := by
  obtain ⟨z,u,rfl⟩ := List.mem_map.mp p
  refine ⟨freshTop u,?_⟩
  intro y f e
  rcases parts.mp f with rfl|⟨a,v,rfl⟩|⟨a,v,rfl⟩|⟨a,v,rfl⟩
  · simp [build] at e
  · simp [armRow,top] at e;omega
  · have := b _ v
    simp [midRow,arm,top] at e
    omega
  rw [topRow] at e
  obtain ⟨_,_,t⟩ := List.mem_map.mp e
  unfold mid top at t
  omega

#print axioms legal
#print axioms fringe
end ForkDual
end Envelope
