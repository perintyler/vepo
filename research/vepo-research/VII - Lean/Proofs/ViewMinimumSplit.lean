import ViewMinimumBase
namespace Cache
namespace ViewMinimum
open ViewProbes ViewSample ViewCertificate ViewMerge ViewBundle ViewSplit ViewRefine Recode ViewCore ViewBatch ViewFirst ViewShared ViewInterval ViewLoop ViewIndex ViewReset SingletonTrace Residence Causal Preview Belief Obligation Holding BudgetOrder Compile BudgetCompare

variable {X E O U K : Type} {L : List (Event X E) → Prop} {P : Except E X → Prop}
  {g : Label X E O} {h : Label X E U} {f : X → K} {c : Cap K}
  {s t : O} {e : Event K E} {k : K} {r : Except E X}

variable {d : Nat} {q y : List (Event X E)} {x : Event X E}
  {g₀ : View K E → O} {A : List (Event X E) → Prop}
  {u : O → List K} {v : View K E}

variable {ts us : List (List (Event X E))}

variable {m n : Nat} {w : List (Event X E)}
  {G : Nat → View K E → O}

variable {J : Type} {fine : X → J} {cap : Cap J} {proj : J → K}
  {projector : View J E → View K E}

variable {T : X → Prop} {l : List X}

variable {i j a b : X}

variable {xs ys : List X} {ok : X → Bool}

variable {bs : List X}

variable [DecidableEq K] [DecidableEq J]


def Exchange (bs xs : List X) (ok : X → Bool) (f : X → K) (fine : X → J) :=
  ∃ extra : List X, extra⊆xs ∧ extra.length≤2 ∧
    (bs++extra).length≤xs.length ∧ Adequate (bs++extra) ok f fine

omit [DecidableEq J] [DecidableEq K] in
theorem keep (b : Basis bs ok f) (l : List X) : Reaches (bs++l) ok f := by
  intro a t
  obtain ⟨x,m,u,e⟩ := b.1 _ t
  exact ⟨x,List.mem_append_left _ m,u,e⟩

theorem split (r : Reaches ys ok f) (m : i∈ys) (n : j∈ys)
    (e : f i=f j) (z : fine i≠fine j) : Adequate ys ok f fine :=
  ⟨r,fun _ h => (z (agree h m n e)).elim⟩

theorem oneSplit (b : Basis bs ok f) (h : Reaches xs ok f) (m : i∈xs) (n : j∈xs)
    (e : f i=f j) (z : fine i≠fine j) (u : ok i=true) : Exchange bs xs ok f fine := by
  have len := repeatKey b h m n u (fun r => z (congrArg fine r)) e
  obtain ⟨a,k,_,w⟩ := b.1 i u
  by_cases t : fine a=fine i
  · exact ⟨[j],by simpa,by simp,by simpa using len,
      ViewMinimum.split (keep b [j]) (List.mem_append_left _ k) (by simp : j∈bs++[j])
        (w.trans e) (t ▸ z)⟩
  exact ⟨[i],by simpa,by simp,by simpa using len,
    ViewMinimum.split (keep b [i]) (List.mem_append_left _ k) (by simp : i∈bs++[i]) w t⟩

theorem fromSplit (b : Basis bs ok f) (h : Reaches xs ok f)
    (m : i∈xs) (n : j∈xs) (e : f i=f j) (z : fine i≠fine j) :
    Exchange bs xs ok f fine := by
  cases u : ok i
  · cases v : ok j
    · have len := two b h m n u v (fun r => z (congrArg fine r))
      exact ⟨[i,j],by simp [m,n],by simp,by simpa using len,
        ViewMinimum.split (keep b [i,j]) (by simp) (by simp) e z⟩
    exact oneSplit b h n m e.symm (Ne.symm z) v
  exact oneSplit b h m n e z u

theorem witness (v : mismatch xs f fine=some (i,j)) :
    i∈xs ∧ j∈xs ∧ f i=f j ∧ fine i≠fine j := by
  have p : (i,j)∈pairs xs := List.mem_of_find?_eq_some v
  obtain ⟨x,m,z⟩ := List.mem_flatMap.mp p
  obtain ⟨y,n,e⟩ := List.mem_map.mp z
  cases e
  exact ⟨m,n,found v⟩

#print axioms keep
#print axioms split
#print axioms oneSplit
#print axioms fromSplit
#print axioms witness
end ViewMinimum
end Cache
