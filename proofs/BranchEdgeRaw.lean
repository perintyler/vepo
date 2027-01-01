import BranchEdgeList
namespace Envelope
namespace HistoryBranchEdge
open HistoryBranchMask HistoryBranchLocal HistoryBranchTest HistoryBranchJoint HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

variable {n : Nat} {s t g : Pattern n} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat} {w : Word}

variable {R : Type} {f : Pattern n → Word → R} {ws : List Word} {u v : Pattern n}
variable {A : Pattern n → Prop} {j : Fin n}

variable {k : Fin n} {l : List (Fin n)} {d : Nat}

def Ends (s t u v : Pattern n) := (u=s ∧ v=t) ∨ (u=t ∧ v=s)

def Sole (f : Pattern n → Word → R) (s t : Pattern n) :=
  ∃ ws, LegalList n ws ∧ ∀ u v, EqualOn f u v ws ↔ u=v ∨ Ends s t u v

theorem above (c : Channel f) (a : Required s t) (b : Above s t) : Sole f s t :=
  ⟨HistoryBranchMask.menu s t,fun _ m => (HistoryBranchMask.safe m).1,
    fun _ _ => HistoryBranchMask.law c a b⟩

theorem compareTwo :
    HistoryBranchRaw.raw s (scan [i,j] 2)=HistoryBranchRaw.raw t (scan [i,j] 2) ↔
      (s i=true ∧ s j=true ↔ t i=true ∧ t j=true) := by
  rw [HistoryBranchRaw.law _ _ (permitted _ _),
    HistoryBranchTest.threshold _ (by simp) (by decide),
    HistoryBranchTest.threshold _ (by simp) (by decide)]
  cases a : s i <;> cases b : s j <;> cases d : t i <;> cases e : t j <;> simp [a,b,d,e]

theorem outside (h : EqualOn HistoryBranchRaw.raw u v (rawEdge i)) (d : u≠v) :
    ∀ j, j≠i → u j=false ∧ v j=false := by
  have a := (omitLaw (rawChannel n) (i:=i) (s:=u) (t:=v)).mp fun w m =>
    h _ (List.mem_append_left _ m)
  have b := flipOnly a d
  intro j z
  have e := compareTwo (s:=u) (t:=v) (i:=i) (j:=j) |>.mp
    (h _ (List.mem_append_right _ (List.mem_map.mpr ⟨j,by simp [others,z],rfl⟩)))
  rw [← a j z]
  rw [b] at e
  cases q : u i <;> simp_all [toggled]

theorem decideEnd (a : ∀ j, j≠i → u j=false) : u=zero n ∨ u=point i := by
  cases b : u i
  · left;funext j;by_cases d : j=i <;> simp [zero,sameBit,d,b,a]
  right;funext j;by_cases d : j=i <;> simp [point,d,b,a]

theorem collision (i : Fin n) :
    EqualOn HistoryBranchRaw.raw (zero n) (point i) (rawEdge i) := by
  intro w m
  rcases List.mem_append.mp m with p|p
  · exact (omitLaw (rawChannel n) (i:=i) (s:=zero n) (t:=point i)).mpr
      (fun j d => by simp [zero,sameBit,point,d]) _ p
  obtain ⟨j,h,rfl⟩ := List.mem_map.mp p
  simp [others] at h
  rw [compareTwo]
  simp [zero,point,sameBit,h]

theorem isolate (i : Fin n) : Sole HistoryBranchRaw.raw (zero n) (point i) := by
  refine ⟨rawEdge i,edgeSafe i,?_⟩
  intro u v
  constructor
  · intro e
    by_cases d : u=v
    · exact .inl d
    have a := outside e d
    have x := decideEnd (i:=i) fun j z => (a j z).1
    have y := decideEnd (i:=i) fun j z => (a j z).2
    unfold Ends
    grind
  rintro (rfl|⟨rfl,rfl⟩|⟨rfl,rfl⟩) w m
  · rfl
  · exact collision i _ m
  exact (collision i _ m).symm

#print axioms above
#print axioms compareTwo
#print axioms outside
#print axioms decideEnd
#print axioms collision
#print axioms isolate
end HistoryBranchEdge
end Envelope
