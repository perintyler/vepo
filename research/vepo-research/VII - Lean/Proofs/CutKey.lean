import CutProject
namespace CutModel
namespace Residue

def Over (I : Nat → Prop) (A : Test) := ∀ i b, A i b → I i
def Same (I : Nat → Prop) (T U : Family) :=
  ∀ A, Over I A → (Allows T A ↔ Allows U A)
def PairKey (I : Nat → Prop) (T U : Family) :=
  ∀ i u j v, I i → I j → (Possible T i u j v ↔ Possible U i u j v)

def ask (i : Nat) (u : Bool) (j : Nat) (v : Bool) : Test :=
  fun k b => (k=i ∧ b=u) ∨ (k=j ∧ b=v)

theorem askPair (T : Family) (i u j v) :
    Allows T (ask i u j v) ↔ Possible T i u j v := by
  constructor
  · rintro ⟨x,t,a⟩
    exact ⟨x,t,a _ _ (.inl ⟨rfl,rfl⟩),a _ _ (.inr ⟨rfl,rfl⟩)⟩
  rintro ⟨x,t,a,b⟩
  refine ⟨x,t,?_⟩
  rintro _ _ (⟨rfl,rfl⟩|⟨rfl,rfl⟩) <;> assumption

variable {T U : Family} {I : Nat → Prop}

theorem key (a : Local T) (b : Local U) : Same I T U ↔ PairKey I T U := by
  constructor
  · intro h i u j v p q
    rw [← askPair,← askPair]
    apply h
    rintro _ _ (⟨rfl,rfl⟩|⟨rfl,rfl⟩) <;> assumption
  intro h A m
  rw [a,b]
  exact ⟨fun t i u j v p q => (h i u j v (m _ _ p) (m _ _ q)).mp (t i u j v p q),
    fun t i u j v p q => (h i u j v (m _ _ p) (m _ _ q)).mpr (t i u j v p q)⟩

theorem cutKey {f g : Energy} (a : Switchable f) (b : Switchable g) :
    Same I (Best f) (Best g) ↔ PairKey I (Best f) (Best g) :=
  key (localBest a) (localBest b)

#print axioms cutKey
end Residue
end CutModel
