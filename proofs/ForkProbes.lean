import ForkWinners
namespace Envelope
namespace ForkClass
open RankedFork AuditWalk KeepTrial
variable {ids w : Word} {es : Edges} {I : Nat → Prop} {H G : Row} {a b x y c d i B k m n : Nat}

def probe (x y k : Nat) := x :: List.replicate (k-1) y

theorem size (t : 2≤k) : (probe x y k).length=k := by
  simp [probe]
  omega

theorem supports (t : 2≤k) : c∈probe x y k ↔ c=x ∨ c=y := by
  simp [probe,List.mem_replicate,show k-1≠0 by omega]

theorem ports (t : 2≤k) (u : I x) (v : I y) : Over I (probe x y k) := by
  intro z h
  rcases (supports t).mp h with rfl|rfl <;> assumption

theorem both (t : 2≤k) (d : x≠y) : Mixed (probe x y k) :=
  ⟨x,(supports t).mpr (.inl rfl),y,(supports t).mpr (.inr rfl),d⟩

def Tests (I : Nat → Prop) (H : Row) (i k : Nat) :=
  ∀ x y, I x → I y → x≠y → Best H (probe x y k) i k

theorem tests (v : ¬I i) (s : i<B) (t : 2≤k) (g : Through I H (row I B i) k) :
    Tests I H i k := by
  intro x y u z d
  have e := size (x:=x) (y:=y) t
  have o := ports t u z
  have a := modelWins v s o (both t d)
  rw [e] at a
  exact (g _ o (by omega) (by omega) i k).mpr a

theorem required (r : UnitRows I H) (m : Many I) (v : ¬I i) (t : 2≤k)
    (a : Tests I H i k) : Direct I H i ∧ Limit I H i k := by
  refine ⟨⟨?_,?_⟩,?_⟩
  · intro x u
    obtain ⟨y,z,d⟩ := RankedFork.other m x
    exact (ones r (ports t u z) v (a x y u z d).1).2 (size t).symm x List.mem_cons_self
  · intro x y u z d c _ p q
    have f : ∀ j∈probe x y k, H j c 1 := by
      intro j e
      rcases (supports t).mp e with rfl|rfl <;> assumption
    have l := (a x y u z d).2 _ _ (flat f)
    rw [size t,Nat.mul_one] at l
    unfold Before at l
    omega
  intro x y u z d n h
  exact (a x y u z d).2 y n ⟨n,0,h,repeated r z _,rfl⟩

theorem enough (r : UnitRows I H) (v : ¬I i) (s : i<B)
    (f : Direct I H i) (b : Limit I H i k) : Through I H (row I B i) k := by
  intro w o l u
  by_cases a : Mixed w
  · exact equalAt (wins r f b o a u) (modelWins v s o a)
  cases w with
  | nil => simp at l
  | cons x w =>
    exact equalAt (constant r o a List.mem_cons_self) (constant rowUnit o a List.mem_cons_self)

theorem criterion (r : UnitRows I H) (m : Many I) (v : ¬I i) (s : i<B) (t : 2≤k) :
    Through I H (row I B i) k ↔ Direct I H i ∧ Limit I H i k :=
  ⟨fun g => required r m v t (tests v s t g),fun a => enough r v s a.1 a.2⟩

theorem sparse (r : UnitRows I H) (m : Many I) (v : ¬I i) (s : i<B) (t : 2≤k) :
    Through I H (row I B i) k ↔ Tests I H i k :=
  ⟨tests v s t,fun a => (criterion r m v s t).mpr (required r m v t a)⟩

#print axioms criterion
#print axioms sparse
end ForkClass
end Envelope
