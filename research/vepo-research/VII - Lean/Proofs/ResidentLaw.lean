import GreedyCuts
import Trace
namespace Resident

def allowed {R : Type} {n : Nat} (A : Fin n → Bag R) (fit : Bag R → Prop) : Step :=
  fun a b => fit (live A a b)

variable {R : Type} {n k : Nat} {A : Fin n → Bag R} {fit : Bag R → Prop}

theorem trimming (d : Closed fit) : Extend (allowed A fit) n := by
  intro a b z l _ zn f
  exact ⟨z,Nat.le_refl _,zn,d _ _ (narrow l (Nat.le_refl _)) f⟩

theorem greedyLaw (d : Closed fit) :
    Schedule (· ≤ ·) A fit k ↔
    (k = 0 ∨ fit (fun _ => False)) ∧ greedy (allowed A fit) n k = n := by
  have gap : live A n n = fun _ => False := by
    funext r
    apply propext
    exact ⟨fun ⟨_,p,l,_⟩ => by omega,False.elim⟩
  by_cases z : k = 0
  · subst k
    rw [fixedLaw d]
    simp only [greedy,true_or,true_and]
    constructor
    · rintro ⟨c,⟨a,b,_⟩,_⟩
      exact a.symm.trans b
    · intro e
      exact ⟨fun _ => 0,⟨rfl,e,fun _ _ _ _ => Nat.le_refl _⟩,fun _ l => by omega⟩
  have law (ok : fit (fun _ => False)) :
      Schedule (· ≤ ·) A fit k ↔ greedy (allowed A fit) n k = n := by
    rw [fixedLaw d]
    exact optimal (trimming d) (by unfold allowed; rwa [gap])
  constructor
  · intro h
    obtain ⟨B,c,f,p⟩ := h
    have ok := d (fun _ => False) _ (fun _ l => l.elim) (f 0 (by omega))
    exact ⟨.inr ok,(law ok).mp ⟨B,c,f,p⟩⟩
  · rintro ⟨a,g⟩
    exact (law (a.resolve_left z)).mpr g

variable {V C O : Type} {legal : Trace.Input R V → Prop} {x : Trace.Input R V}
  {m : Fin n → Trace.Observer R V C O}

def attainable (legal : Trace.Input R V → Prop) (x : Trace.Input R V)
    (m : Fin n → Trace.Observer R V C O) (fit : Bag R → Prop) (k : Nat) :=
  ∃ B, Convex k B ∧ (∀ i, i < k → fit (B i)) ∧
    Works (· ≤ ·) (fun q => Trace.Cert legal x (m q)) k B

theorem mandatoryBound (h : attainable legal x m fit k) :
    Schedule (· ≤ ·) (fun q => Trace.Local legal x (m q)) fit k := by
  obtain ⟨B,c,f,a⟩ := h
  exact ⟨B,c,f,necessary (fun _ s v _ l => Trace.forced.mp l s v) a⟩

theorem leastLaw (d : Closed fit) (h : ∀ q, Trace.Least legal x (m q) (A q)) :
    attainable legal x m fit k ↔
    (k = 0 ∨ fit (fun _ => False)) ∧ greedy (allowed A fit) n k = n := by
  rw [← greedyLaw d]
  constructor
  · rintro ⟨B,c,f,a⟩
    exact ⟨B,c,f,necessary (fun q => (h q).2) a⟩
  · rintro ⟨B,c,f,p⟩
    exact ⟨B,c,f,A,fun q => (h q).1,p⟩

theorem traceLaw (d : Closed fit) (h : Trace.Replaceable legal x) :
    attainable legal x m fit k ↔
    (k = 0 ∨ fit (fun _ => False)) ∧
    greedy (allowed (fun q => Trace.Active legal x (m q)) fit) n k = n :=
  leastLaw d (fun _ => Trace.leastActive h)

#print axioms greedyLaw
#print axioms mandatoryBound
#print axioms leastLaw
#print axioms traceLaw
end Resident
