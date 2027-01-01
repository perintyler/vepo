import CutSharp
namespace CutModel
namespace Residue

def Limited (I : Nat → Prop) (k : Nat) (T U : Family) :=
  ∀ l : Tests, l.length≤k → Over I (gave l) → (Allows T (gave l) ↔ Allows U (gave l))

def scan : Tests → Observer
  | [] => .done true
  | (i,b)::ls => .ask i (fun u => u==b) (fun _ => scan ls)

theorem reads (I : Nat → Prop) (l : Tests) (h : Over I (gave l)) :
    Restricted I (scan l) := by
  induction l with
  | nil => simp [Restricted,scan,Trace.reads]
  | cons p l ih =>
    specialize ih (fun i b t => h i b (List.mem_cons_of_mem _ t))
    intro x
    rw [scan,Trace.reads,List.forall_mem_cons]
    exact ⟨h _ p.2 (List.mem_cons.mpr (.inl rfl)),ih x⟩

theorem scanLaw (x : Bits) (l : Tests) :
    Trace.log x (scan l)=List.replicate l.length true ↔ Agree (gave l) x := by
  induction l with
  | nil => simp [scan,Trace.log,Agree,gave]
  | cons p l ih =>
    rw [scan,Trace.log,List.length_cons,List.replicate_succ,List.cons.injEq,ih]
    rw [beq_iff_eq]
    constructor
    · rintro ⟨a,b⟩ i d u
      rcases List.mem_cons.mp u with e|e
      · rw [← e] at a;exact a
      exact b i d e
    intro a
    exact ⟨a _ _ (List.mem_cons.mpr (.inl rfl)),fun i d u => a i d (List.mem_cons_of_mem _ u)⟩

variable {T U : Family} {I : Nat → Prop} {k : Nat}

theorem fromTraces (t : Traces I T U) (k : Nat) : Limited I k T U := by
  intro l _ h
  have u := t (scan l) (reads I l h) (List.replicate l.length true)
  simp only [Record,scanLaw] at u
  exact u

theorem pass (b : Width U k) (s : Limited I k T U)
    {A : Test} (a : Over I A) (t : Allows T A) : Allows U A := by
  apply Classical.byContradiction
  intro c
  obtain ⟨l,n,u,h⟩ := b A c
  obtain ⟨x,p,q⟩ := t
  exact h ((s l n (fun i v r => a i v (u i v r))).mp
    ⟨x,p,fun i v r => q _ _ (u i v r)⟩)

theorem whole (a : Width T k) (b : Width U k) (s : Limited I k T U) : Same I T U :=
  fun _ r => ⟨pass b s r,pass a (fun l h t => (s l h t).symm) r⟩

theorem replay (s : Same I T U) : Traces I T U := by
  have aux {F G : Family} (z : Same I F G) (m : Observer) (h : Restricted I m)
      (l : List Bool) (p : Record F m l) : Record G m l := by
    obtain ⟨x,q,rfl⟩ := p
    let A : Test := fun i b => i∈Trace.reads x m ∧ b=x i
    have y := (z A (fun i _ r => h _ i r.1)).mp ⟨x,q,fun _ _ r => r.2.symm⟩
    obtain ⟨w,f,g⟩ := y
    exact ⟨w,f,(Trace.replay (x:=x) (y:=w) (m:=m)
      (fun i t => (g i _ ⟨t,rfl⟩).symm)).symm⟩
  exact fun m h l => ⟨aux s m h l,aux (fun A p => (s A p).symm) m h l⟩

theorem keyWidth (a : Width T k) (b : Width U k) :
    Traces I T U ↔ Limited I k T U :=
  ⟨fun h => fromTraces h _,fun s => replay (whole a b s)⟩

#print axioms keyWidth
end Residue
end CutModel
