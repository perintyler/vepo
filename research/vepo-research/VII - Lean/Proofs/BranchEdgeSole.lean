import BranchEdgeRaw
namespace Envelope
namespace HistoryBranchEdge
open HistoryBranchMask HistoryBranchLocal HistoryBranchTest HistoryBranchJoint HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

variable {n : Nat} {s t g : Pattern n} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat} {w : Word}

variable {R : Type} {f : Pattern n → Word → R} {ws : List Word} {u v : Pattern n}
variable {A : Pattern n → Prop} {j : Fin n}

variable {k : Fin n} {l : List (Fin n)} {d : Nat}

theorem must (c : Channel f) (d : s≠t) (p : Sole f s t) : Required s t := by
  obtain ⟨l,a,e⟩ := p
  apply Classical.byContradiction
  intro b
  have h : Adequate f s (fun u => u≠t) :=
    sufficient c.chain fun u r z => b (z ▸ r)
  apply d
  symm
  apply h l a
  · intro u y k
    have m := (e _ _).mp k
    unfold Ends at m
    grind
  exact (e _ _).mpr (.inr (.inl ⟨rfl,rfl⟩))

theorem symmetric (p : Sole f s t) : Sole f t s := by
  obtain ⟨l,a,e⟩ := p
  exact ⟨l,a,fun u v => by rw [e,Ends,Ends];grind⟩

theorem rawLaw (d : s≠t) : Sole HistoryBranchRaw.raw s t ↔ Required s t := by
  refine ⟨must (rawChannel n) d,?_⟩
  intro a
  by_cases b : Above s t
  · exact above (rawChannel n) a b
  obtain ⟨i,r⟩ := bottom a b
  rcases r with ⟨rfl,rfl⟩|⟨rfl,rfl⟩
  · exact isolate i
  exact symmetric (isolate i)

theorem narrow (a : Sole answer (zero n) (point i)) : n=1 := by
  obtain ⟨l,o,h⟩ := a
  have p := (h (zero n) (point i)).mpr (.inr (.inl ⟨rfl,rfl⟩))
  have b (j : Fin n) : j=i := by
    apply Classical.byContradiction
    intro z
    have e := (h (point j) (toggled (point j) i)).mp
      (fun w m => parallel (o w m) (p w m) (point j))
    rcases e with r|⟨r,_⟩|⟨r,_⟩
    · have := congrFun r i
      simp [toggled] at this
    · have := congrFun r j
      simp [point,zero,sameBit] at this
    have := congrFun r j
    simp [point,z] at this
  have := i.isLt
  have h0 := congrArg Fin.val (b ⟨0,by omega⟩)
  by_cases v : n≥2
  · have h1 := congrArg Fin.val (b ⟨1,by omega⟩)
    simp at h0 h1
    omega
  omega

#print axioms must
#print axioms symmetric
#print axioms rawLaw
#print axioms narrow
end HistoryBranchEdge
end Envelope
