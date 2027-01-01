import RelayRestricted
namespace Envelope
namespace Ballot
open Prune Leaves Attached Routed
variable {I : Nat → Prop} {H G : Row} {B K s a x y z c n k m T : Nat} {w : Word} {E : Extension}

structure Rule (B c : Nat) where
  precedes : Nat → Prop
  old : ∀ d, d<B → (precedes d ↔ c≤d)

def ranked (r : Nat → Nat) (p : ∀ d, d<B → (r c≤r d ↔ c≤d)) : Rule B c :=
  ⟨fun d => r c≤r d,p⟩

def First (B c : Nat) : Rule B c :=
  ⟨fun d => c≤d,fun _ _ => Iff.rfl⟩

def Last (B c : Nat) : Rule B c :=
  ⟨fun d => d<B ∧ c≤d,fun _ l => by simp [l]⟩

def Chooses (r : Rule B c) (H : Row) (w : Word) :=
  ∃ n, Sum H w c n ∧ ∀ d k, Sum H w d k → n<k ∨ (n=k ∧ r.precedes d)

def Tie (r : Rule B c) (H : Row) (w : Word) (n : Nat) :=
  ∀ d, B≤d → Sum H w d n → r.precedes d

variable {r t : Rule B c}

theorem factor (b : c<B) :
    Chooses r H w ↔ ∃ n, Best H w c n ∧ Tie r H w n := by
  constructor
  · rintro ⟨n,u,v⟩
    refine ⟨n,⟨u,fun d k a => ?_⟩,fun d _ a => ?_⟩
    · rcases v d k a with l|⟨e,y⟩
      · exact .inl l
      by_cases p : d<B
      · exact .inr ⟨e,(r.old d p).mp y⟩
      exact .inr ⟨e,by omega⟩
    exact ((v d n a).resolve_left (Nat.lt_irrefl _)).2
  rintro ⟨n,⟨u,v⟩,z⟩
  refine ⟨n,u,fun d k a => ?_⟩
  rcases v d k a with l|⟨e,y⟩
  · exact .inl l
  by_cases p : d<B
  · exact .inr ⟨e,(r.old d p).mpr y⟩
  exact .inr ⟨e,z d (by omega) (e.symm ▸ a)⟩

theorem boundary (b : c<B) (e : Exact H G w) :
    (Chooses r H w ↔ Chooses t G w) ↔
      ∀ n, Best H w c n → (Tie r H w n ↔ Tie t G w n) := by
  rw [factor b,factor b]
  constructor
  · intro a n p
    constructor
    · intro z
      obtain ⟨m,u,v⟩ := a.mp ⟨n,p,z⟩
      rwa [show n=m from (unique ((e c n).mp p) u).2]
    intro z
    obtain ⟨m,u,v⟩ := a.mpr ⟨n,(e c n).mp p,z⟩
    rwa [show n=m from (unique p u).2]
  intro d
  exact exists_congr fun n => by rw [←e c n]; exact and_congr_right (d n)

#print axioms boundary
end Ballot
end Envelope
