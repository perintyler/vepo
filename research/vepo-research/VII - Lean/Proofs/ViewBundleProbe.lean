import ViewBundleLift
namespace Cache
namespace ViewBundle
open ViewSplit ViewRefine Recode ViewCore ViewBatch ViewFirst ViewShared ViewInterval ViewLoop ViewIndex ViewReset SingletonTrace Residence Causal Preview Belief Obligation Holding BudgetOrder Compile BudgetCompare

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

def Quiet (q : List (Event X E)) := ∀ x∈q, x.2=false

def ask (E : Type) (x : X) : Event X E := (.ok x,true)

def probes (L : List (Event X E) → Prop) (R : List (Event X E) → X → Prop) (t : List (Event X E)) :=
  ∃ q x, L q ∧ R q x ∧ t=q++[ask E x]

variable {R : List (Event X E) → X → Prop} {i : X}

theorem silence : Quiet ([] : List (Event X E)) := by simp [Quiet]

theorem last (a : Quiet w) (m : q++x::y=w++[ask E i]) (b : x.2=true) :
    q=w ∧ x=ask E i ∧ y=[] := by
  rcases List.append_eq_append_iff.mp m with ⟨l,h,z⟩|⟨l,h,z⟩
  · cases l with
    | nil => simp_all
    | cons e l =>
      have v := (List.cons.inj z).1
      have u := a x (by rw [h,v];simp)
      simp [b] at u
  rcases List.append_eq_singleton_iff.mp z.symm with ⟨rfl,k⟩|⟨_,k⟩
  · rw [List.append_nil] at h
    exact ⟨h,(List.cons.inj k).1,(List.cons.inj k).2⟩
  cases k

def Silent (L : List (Event X E) → Prop) := ∀ w, L w → Quiet w

theorem source (s : Silent L) (m : union L (probes L R) (q++x::y)) (b : x.2=true) :
    L q ∧ ∃ i, R q i ∧ x=ask E i ∧ y=[] := by
  rcases m with m|⟨w,i,a,r,e⟩
  · have u := s _ m x (by simp)
    simp [b] at u
  obtain ⟨rfl,rfl,rfl⟩ := last (s _ a) e b
  exact ⟨a,i,r,rfl,rfl⟩

theorem restrictTargets (s : Silent L) (h : ∀ q i, R q i → T i) :
    Targets (union L (probes L R)) T := by
  rintro i ⟨q,y,m⟩
  obtain ⟨_,j,z,u,_⟩ := source s (x:=(.ok i,true)) m rfl
  simp [ask] at u
  exact u.symm ▸ h _ _ z

theorem supported (s : Silent L) : ViewReset.Supported L (union L (probes L R)) f 0 := by
  intro q x y m b
  exact ⟨q,[],by simpa using (source s m b).1,by simp [observe]⟩

theorem baseZero (s : Silent L) (f : X → K) (c : Cap K) : First L f c 0 := by
  refine ⟨⟨fun _ => [],fun _ _ => rfl,fun _ _ _ => by simp [Fits],?_⟩,fun _ _ => Nat.zero_le _⟩
  rintro q ⟨r,b⟩ y m
  have t : b=false := s _ m (r,b) (by simp)
  subst b
  cases r <;> simp [Hit,Allowed,encode]

theorem readAt (a : L q) :
    labelAt L f w 0 q y=observe f 0 q [] := by
  have b : known L f 0 (observe f 0 q y) := ⟨q,[],by simpa,by simp [observe]⟩
  unfold labelAt revised old
  rw [ViewReset.used b]
  simp [observe]

theorem common (s : Silent L) (a : L w) (h : ViewFirst.Possible L (probes L R) f w c) :
    ∃ u, Fits c u ∧ ∀ q i, L q → R q i →
      q.map (encode f)=w.map (encode f) → f i∈u := by
  obtain ⟨p,b⟩ := (firstLaw a (baseZero s f c)).mp h
  · refine ⟨p (observe f 0 w []),?_,?_⟩
    · have r : Fits c (p (labelAt L f w 0 w [])) := b.2.1 w [] (.inl (by simpa))
      rwa [readAt a] at r
    intro q i t m e
    have v : f i∈p (labelAt L f w 0 q [ask E i]) :=
      (b.2.2 q (ask E i) [] (.inr ⟨q,i,t,m,rfl⟩)).1
    rw [readAt t] at v
    simpa [observe,e] using v


#print axioms silence
#print axioms last
#print axioms source
#print axioms restrictTargets
#print axioms supported
#print axioms baseZero
#print axioms readAt
#print axioms common
end ViewBundle
end Cache
