import ForkCount
namespace Envelope
namespace ForkHorizon
open RankedFork AuditWalk ForkClass
variable {ids w hs : Word} {es : Edges} {I : Nat → Prop} {H : Row} {a b x y z c d i B h k m n : Nat}

def cost (k n : Nat) := if k=2 then n*(n-1)/2 else n*(n-1)

theorem twice (ids : Word) (k : Nat) :
    2*(panel k ids).length =
      if k=2 then ids.length*(ids.length-1) else 2*(ids.length*(ids.length-1)) := by
  induction ids with
  | nil => simp [panel]
  | cons x ids ih =>
    have h : ids.length≤ids.length*ids.length := by
      cases ids <;> simp [Nat.succ_mul,Nat.mul_succ]
    by_cases a : k=2 <;>
      simp [panel,batch,a,Nat.succ_mul,Nat.mul_sub] at ih ⊢ <;> omega

theorem price : (panel k ids).length=cost k ids.length := by
  have h := twice ids k
  unfold cost
  split at h <;> split <;> omega

theorem exactPerm {u : Word} {G : Row} (e : u.Perm w) (a : Exact H G u) : Exact H G w := by
  have eq : ∀ (R : Row) c n, Sum R w c n ↔ Sum R u c n :=
    fun _ _ _ => ⟨permute e.symm,permute e⟩
  intro c n
  simp only [Best,eq]
  exact a _ _

theorem universal (d : ids.Nodup) (m : Many (visible ids)) (v : World (visible ids) B i)
    (t : 2≤k) : Universal ids B i k (panel k ids) := by
  constructor
  · intro w a
    obtain ⟨x,u,y,b,_,rfl⟩ := typed d a
    have e := size (x:=x) (y:=y) t
    exact ⟨ports t u b,by rwa [ask,e],Nat.le_of_eq e⟩
  intro es _ f
  apply allProbes m v unit t
  intro x y u b g
  obtain ⟨w,p,q⟩ := contains (ids:=ids) (k:=k) u b g
  exact exactPerm q (f w p)

theorem optimum (d : ids.Nodup) (m : Many (visible ids)) (h : Below (visible ids) B)
    (v : i∉ids) (r : i<B) (t : 2≤k) :
    (∃ tests, Universal ids B i k tests ∧ tests.length≤n) ↔ cost k ids.length≤n := by
  constructor
  · rintro ⟨tests,s,l⟩
    rw [←price]
    apply Nat.le_trans _ l
    apply cheap (clean d t)
    intro w a
    obtain ⟨x,u,y,b,g,rfl⟩ := typed d a
    exact necessary (T:=B) ⟨h,r,v,u,b,g⟩ r t s
  intro l
  exact ⟨_,universal d m ⟨Nat.le_of_lt r,v⟩ t,by rwa [price]⟩

#print axioms price
#print axioms universal
#print axioms optimum
end ForkHorizon
end Envelope
