import WalkBundle
namespace Envelope
namespace Interval
open AuditWalk
variable {lo mid hi : Edges} {D : Labels} {x y z a b c n m k : Nat} {ids w : Word}

def Between (lo hi mid : Edges) := lo ⊆ mid ∧ mid ⊆ hi

theorem more (a : lo ⊆ hi) (p : Walk lo x y n) : Walk hi x y n := by
  induction p with
  | start => exact .start
  | step _ e t => exact .step t (a e)

theorem transport (a : lo ⊆ mid) (s : Local lo x D) (c : Closed mid D) : Local mid x D := by
  refine ⟨s.zero,c,fun z n t ne => ?_⟩
  obtain ⟨y,m,e,r,u⟩ := s.down z n t ne
  exact ⟨y,m,a e,r,u⟩

theorem robust (h : lo ⊆ hi) (a : Accurate lo x D) :
    (∀ mid, Between lo hi mid → Accurate mid x D) ↔ Closed hi D := by
  constructor
  · intro t
    exact (complete (t hi ⟨h,fun _ e => e⟩)).closed
  intro c mid m
  exact sound (transport m.1 (complete a) (fun y z e => c y z (m.2 e)))

def robustSheet (lo hi : Edges) (x : Nat) (ds : Sheet) :=
  check lo x ds && hi.all (edge (labels ds))

theorem robustLaw (h : lo ⊆ hi) {ds : Sheet} :
    robustSheet lo hi x ds=true ↔ ∀ mid, Between lo hi mid → Lists mid x ds := by
  rw [robustSheet,Bool.and_eq_true,checkLaw,edgeLaw]
  constructor
  · rintro ⟨v,c⟩ mid m
    obtain ⟨f,l⟩ := spec.mp v
    exact spec.mpr ⟨f,transport m.1 l (fun y z e => c y z (m.2 e))⟩
  intro p
  exact ⟨p lo ⟨fun _ e => e,h⟩,(spec.mp (p hi ⟨h,fun _ e => e⟩)).2.closed⟩

#print axioms robustLaw
end Interval
end Envelope
