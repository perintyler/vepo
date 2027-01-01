import ForkNeed
namespace Envelope
namespace Arms

def Binary (E : Extension) := ∀ x, E.fresh x → (E.parents x).length ≤ 2

def relay (B j r u : Nat) : Extension where
  fresh x := B ≤ x ∧ x ≤ B+(j+r)
  parents x := if x=B+j+r then [0] else if B+j ≤ x then
      if x < B+j+u then [B+(j-1),1] else [B+(j-1)]
    else (ramp B (j-1)).parents x

variable {B j r u d x y c n : Nat}

theorem fanBinary (B j r : Nat) : Binary (fan B j r) := by
  intro x _
  simp only [fan]
  repeat' first | split | simp

theorem relayBinary (B j r u : Nat) : Binary (relay B j r u) := by
  intro x _
  simp only [relay,ramp]
  repeat' first | split | simp

theorem fanForks (B j r : Nat) : Forks (fan B j r) r := by
  refine ⟨ports B j r,by simp [ports],?_⟩
  rintro x ⟨a,b⟩ ⟨y,h,z,t,ne⟩
  simp only [fan] at h t
  split at h
  · rename_i eq
    simp [eq] at h t
    omega
  rename_i q
  split at h
  · simp [ports,List.mem_range']
    exact ⟨x-(B+j),by omega,by omega⟩
  rename_i w
  simp [q,w] at t
  split at h <;> rename_i e <;> simp [e] at h t <;> omega

theorem relayForks (B j r u : Nat) : Forks (relay B j r u) (u+1) := by
  refine ⟨(B+(j-1))::ports B j u,by simp [ports],?_⟩
  rintro x _ ⟨y,h,z,t,ne⟩
  simp only [relay,ramp] at h t
  by_cases eq : x=B+j+r
  · simp [eq] at h t;omega
  by_cases a : B+j ≤ x
  · by_cases s : x < B+j+u
    · apply List.mem_cons_of_mem
      simp [ports,List.mem_range']
      exact ⟨x-(B+j),by omega,by omega⟩
    simp [eq,a,s] at h t
    omega
  by_cases g : x=B+(j-1)
  · exact List.mem_cons.mpr (.inl g)
  by_cases b : x=B <;> simp only [ite_eq_right eq,ite_eq_right a,ite_eq_right g] at h t <;>
    simp [b] at h t <;> omega

theorem relaySep (b : 2 < B) : Separate tips (arms d) (relay B j r u) :=
  separate (r:=j+r) b

theorem relayEdges (b : 2 < B) (p : 2 ≤ j)
    (f : (relay B j r u).fresh x) (m : y ∈ (relay B j r u).parents x) :
    y < B+j ∧ y < x ∧ (tips y ∨ (relay B j r u).fresh y) := by
  simp [relay,ramp,tips] at f m ⊢
  repeat' first | split at m | (simp at m;omega)

theorem relayLegal (b : 2 < B) (p : 2 ≤ j) : Legal tips (relay B j r u) := by
  refine ⟨(legal B (j+r)).1,id,fun x a y m => ?_⟩
  obtain ⟨_,lt,s⟩ := relayEdges b p a m
  exact s.imp_right (fun h => ⟨h,lt⟩)

theorem relayFree (b : 2 < B) (p : 2 ≤ j) :
    Free (Path (relay B j r u) (arms d)) (stars B j r) := by
  have fence {z i a} (w : Path (relay B j r u) (arms d) z i a) :
      i ≤ 2 ∨ i=z ∨ i < B+j := by
    induction w with
    | old h => simp [arms,tips] at h;omega
    | self => omega
    | step f m _ ih => have := relayEdges b p f m;omega
  refine ⟨(fanFree (r:=r) (d:=d) b (by omega : 0 < j)).1,?_⟩
  intro y a x _ ne reach
  obtain ⟨_,q⟩ := reach
  have := fence q
  have := (inStar a).1
  omega

#print axioms relayForks
#print axioms relayFree
end Arms
end Envelope
