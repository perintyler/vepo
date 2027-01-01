import PlanPick
namespace Envelope
namespace ForkPlan
open RankedFork OrderedDepth AuditWalk Leaves
variable {ids xs : Word} {a b i j x y c n m B d k e T : Nat}

structure Recipe where
  first : Nat
  second : Nat
  extra : Nat
  target : Nat
  deriving Repr

def other (ids : Word) (a : Nat) := (ids.find? (fun i => i != a)).getD 0

def compile (ids : Word) (B : Nat) : Ask → Recipe
  | .cut a => ⟨a,other ids a,2,a⟩
  | .single i =>
    let a := ids.headD 0
    ⟨a,other ids a,3,if i=B then a else i⟩

def Valid (ids : Word) (B : Nat) (r : Recipe) :=
  r.first∈ids ∧ r.second∈ids ∧ r.first≠r.second ∧ r.extra≤3 ∧ r.target<B

variable {q : Ask} {r : Recipe}

theorem head (m : Many (visible ids)) : ids.headD 0∈ids := by
  obtain ⟨a,_,t,_⟩ := m
  cases ids <;> simp_all [visible]

theorem second (m : Many (visible ids)) (a : Nat) : other ids a∈ids ∧ a≠other ids a := by
  obtain ⟨x,t,d⟩ := RankedFork.other m a
  unfold other
  cases e : ids.find? (fun i => i != a) with
  | none => exact (List.find?_eq_none.mp e _ t (bne_iff_ne.mpr (Ne.symm d))).elim
  | some b =>
    have v := List.find?_some e
    exact ⟨List.mem_of_find?_eq_some e,Ne.symm (bne_iff_ne.mp v)⟩

theorem valid (h : Below (visible ids) B) (m : Many (visible ids))
    (l : Listed (visible ids) B xs) (g : q∈options ids xs) : Valid ids B (compile ids B q) := by
  simp only [options,List.mem_append,List.mem_map] at g
  rcases g with ⟨a,t,rfl⟩|⟨i,v,rfl⟩
  · exact ⟨t,(second m a).1,(second m a).2,by simp [compile],h _ t⟩
  have t := head m
  have := h _ t
  have := (l _ v).1
  exact ⟨t,(second m _).1,(second m _).2,by simp [compile],by simp only [compile];split <;> omega⟩

def extension (r : Recipe) (T : Nat) := bridge r.first r.second T r.extra
def inputs (r : Recipe) (T : Nat) := tipsAt T r.extra

theorem column (h : Below (visible ids) B) (m : Many (visible ids))
    (l : Listed (visible ids) B xs) (g : q∈options ids xs) (u : B≤T)
    (v : World (visible ids) B i) :
    let r := compile ids B q
    Picks (Path (extension r T) (row (visible ids) B i)) (inputs r T) r.target ↔
      test q i=true := by
  simp only [options,List.mem_append,List.mem_map] at g
  rcases g with ⟨a,t,rfl⟩|⟨c,z,rfl⟩
  · have w := second m a
    have f := h a t
    simp only [compile,extension,inputs,test,RankedFork.high,decide_eq_true_eq]
    rw [winner h t w.1 w.2 u v]
    unfold Before
    omega
  have t := head m
  have w := second m (ids.headD 0)
  simp only [compile,extension,inputs,test,eqTo,decide_eq_true_eq]
  split
  · rw [winner h t w.1 w.2 u v]
    unfold Before
    omega
  have p := l _ z
  exact root h t w.1 w.2 u v p.2 (by have := p.1;omega)

#print axioms valid
#print axioms column
end ForkPlan
end Envelope
