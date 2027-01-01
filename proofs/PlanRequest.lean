import PlanRecipe
namespace Envelope
namespace ForkPlan
open RankedFork OrderedDepth AuditWalk Leaves
variable {ids xs : Word} {a b i j x y c n m B d k e T : Nat}

variable {r : Recipe} {q : Ask}

def request (h : Below (visible ids) B) (v : Valid ids B r) (u : B≤T) :
    Request (visible ids) B := by
  let a : Routed.Valid (visible ids) B :=
    ⟨⟨extension r T,inputs r T,good h v.1 v.2.1 u,r.target,v.2.2.2.2⟩,
      fun _ g => safe v.1 v.2.1 u g⟩
  have law : ∀ J, Bound (visible ids) J B → ∀ p : Ballot.Policy (visible ids) B,
      Ballot.sees p J a ↔ ∃ n, Best (Path (extension r T) J) (inputs r T) r.target n := by
    intro J g p
    rw [Ballot.sees,Ballot.factor a.val.small]
    exact ⟨fun ⟨n,b,_⟩ => ⟨n,b⟩,fun ⟨n,b⟩ => ⟨n,b,fun _ l s =>
      False.elim (Nat.not_lt_of_ge l (low v.1 v.2.1 u g s))⟩⟩
  exact ⟨a,fun J g p t => (law J g p).trans (law J g t).symm⟩

theorem range (h : Below (visible ids) B) (v : Valid ids B r) (u : B≤T) :
    Ballot.Later T (request h v u) ∧
    ∀ x, (request h v u).val.val.extension.fresh x → x<T+7 := by
  refine ⟨fun _ f => f.1,?_⟩
  intro x f
  have a : x≤T+r.extra+3 := f.2
  have := v.2.2.2.1
  omega

theorem answer (h : Below (visible ids) B) (m : Many (visible ids))
    (l : Listed (visible ids) B xs) (g : q∈options ids xs) (u : B≤T)
    (v : World (visible ids) B i) (p : Policies (visible ids) B) :
    bit p i (request h (valid h m l g) u)=test q i := by
  rw [Bool.eq_iff_iff,RankedFork.read h]
  exact column h m l g u v

#print axioms range
#print axioms answer
end ForkPlan
end Envelope
