import EmitCheck
namespace Envelope
namespace WalkLayers
open AuditWalk
variable {es gs lo hi : Edges} {ids w : Word} {x y z n m k c : Nat} {ds : Sheet}

def Short (es : Edges) (x y n : Nat) :=
  Walk es x y n ∧ ∀ k, Walk es x y k → n≤k

def sources (es : Edges) := es.map Prod.fst
def destinations (es : Edges) := es.map Prod.snd
def core (es : Edges) (x : Nat) :=
  ((destinations es).filter fun y => decide (y≠x ∧ y∈sources es)).eraseDups
def sink (es : Edges) := (destinations es).any fun y => decide (y∉sources es)

def radius (es : Edges) (x : Nat) :=
  if x∈sources es then (core es x).length + (if sink es then 1 else 0) else 0

theorem internal : y ∈ core es x ↔ y∈destinations es ∧ y≠x ∧ y∈sources es := by
  simp [core]

theorem predecessor (p : Short es x y (n+1)) :
    ∃ z, Short es x z n ∧ (z,y)∈es := by
  cases p.1 with
  | step u e =>
    exact ⟨_,⟨u,fun k v => Nat.le_of_succ_le_succ (p.2 _ (.step v e))⟩,e⟩

theorem vertices (p : Short es x y n) (l : y∈sources es) :
    ∃ v : Word, v.Nodup ∧ v ⊆ core es x ∧ v.length=n ∧
      ∀ i ∈ v, ∃ m, m≤n ∧ Short es x i m := by
  induction n generalizing y with
  | zero => exact ⟨[],by simp⟩
  | succ n ih =>
    obtain ⟨z,q,e⟩ := predecessor p
    have d : z∈sources es := List.mem_map.mpr ⟨(z,y),e,rfl⟩
    obtain ⟨v,t,u,a,b⟩ := ih q d
    have h : y∈core es x := by
      refine internal.mpr ⟨List.mem_map.mpr ⟨(z,y),e,rfl⟩,?_,l⟩
      intro eq
      subst y
      have := p.2 _ .start
      omega
    have no : y∉v := by
      intro i
      obtain ⟨m,g,s⟩ := b _ i
      have := p.2 _ s.1
      omega
    refine ⟨y::v,List.nodup_cons.mpr ⟨no,t⟩,List.cons_subset.mpr ⟨h,u⟩,by simp [a],?_⟩
    intro i j
    rcases List.mem_cons.mp j with rfl|j
    · exact ⟨_,Nat.le_refl _,p⟩
    obtain ⟨m,g,s⟩ := b _ j
    exact ⟨_,by omega,s⟩

#print axioms predecessor
#print axioms vertices
end WalkLayers
end Envelope
