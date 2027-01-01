import WalkCheck
namespace Envelope
namespace Pending
namespace PartialBoundary
open Walks

def core (x : Nat) := 0<x ∧ x<15
def todo (x : Nat) := x=2 ∨ x=6

/-- Two tips. A shortcut from 11 to 2 and partially read rows at 6 and 2. -/
def ps : Parents
  | 14 => [12,1]
  | 13 => [6]
  | 11 => [10,2]
  | i => if 2≤i ∧ i≤12 then [i-1] else []

def target (d : Nat) : Parents := fun x =>
  if (x==2 || x==6) && !(reaches 15 ps d x) then d::ps x else ps x

def ok (p : Parents) (d : Nat) := orderedB 15 p && !reaches 15 p 14 13 &&
  !reaches 15 p 13 14 && wins 15 p 14 13 d

theorem tables : ok ps 1=true ∧ ok (target 0) 0=true ∧
    ∀ d : Fin 15, 0<d.val → ok (target d.val) 1=true := by decide +kernel

theorem result {p : Parents} {d} (h : ok p d=true) :
    maxima (Walk (arcs p)) [14,13]=[14,13] ∧ Picks (Walk (arcs p)) [14,13] d := by
  simp only [ok,Bool.and_eq_true,Bool.not_eq_true'] at h
  obtain ⟨⟨⟨a,b⟩,c⟩,f⟩ := h
  have o := checkedOrder a
  have u : ¬ Reach (Walk (arcs p)) 14 13 :=
    fun r => Bool.noConfusion (b.symm.trans ((checkedReach o (by decide)).mpr r))
  have v : ¬ Reach (Walk (arcs p)) 13 14 :=
    fun r => Bool.noConfusion (c.symm.trans ((checkedReach o (by decide)).mpr r))
  refine ⟨?_,(checkedWin o (by decide) (by decide)).mp f⟩
  unfold maxima
  rw [show [14,13].eraseDups=[14,13] by decide]
  simp [u,v]

theorem starEq {d : Nat} (h : d<15) : star (arcs ps) todo d=arcs (target d) := by
  have p : Ordered 15 ps := checkedOrder (by decide)
  funext x y
  apply propext
  unfold star arcs target
  split
  · rename_i b
    simp only [Bool.and_eq_true,Bool.or_eq_true,beq_iff_eq,Bool.not_eq_true'] at b
    have z : ¬Reach (Walk (arcs ps)) d x :=
      fun e => Bool.noConfusion (b.2.symm.trans ((checkedReach p h).mpr e))
    simp only [List.mem_cons]
    unfold todo
    exact ⟨fun v => Or.elim v Or.inr (fun u => Or.inl u.2.1),
      fun v => Or.elim v (fun u => Or.inr ⟨b.1,u,z⟩) Or.inl⟩
  · rename_i b
    constructor
    · rintro (a|⟨u,_,e⟩)
      · exact a
      · have r : reaches 15 ps d x=false := by
          exact Bool.eq_false_iff.mpr (fun z => e ((checkedReach p h).mp z))
        unfold todo at u
        simp [r,u] at b
    · exact Or.inl

theorem partialOK : Partial core todo (arcs ps) := by
  have inCore : ∀ x y, arcs ps x y → core x ∧ core y := by
    intro x y t
    unfold arcs at t
    unfold core
    unfold ps at t
    split at t <;> simp at t <;> try omega
  have o : Ordered 15 ps := checkedOrder (by decide)
  have lt : ∀ x y n, Walk (arcs ps) x y n → y+n≤x := by
    intro x y n s
    induction s with
    | stay => omega
    | next e _ ih =>
      have := o _ (inCore _ _ e).1.2 _ e
      omega
  exact ⟨⟨15,fun _ a => a.2⟩,inCore,fun x a => by unfold todo at a; unfold core; omega,
    fun x n r => by have := lt x x (n+1) r; omega⟩

theorem counterexample :
    (∀ x, core x → Same (Walk (arcs ps)) (Walk (star (arcs ps) todo x)) [14,13]) ∧
    ¬ Certain core todo (arcs ps) [14,13] := by
  obtain ⟨a,b⟩ := result tables.1
  have one {R : Row} (p : Picks R [14,13] 1) (d : Nat) :
      Picks R [14,13] d ↔ d=1 := by
    constructor
    · rintro ⟨_,_,s⟩
      obtain ⟨_,_,t⟩ := p
      exact (unique s t).1
    · rintro rfl; exact p
  constructor
  · intro x h
    rw [starEq h.2]
    obtain ⟨c,d⟩ := result (tables.2.2 ⟨x,h.2⟩ h.1)
    unfold Same
    rw [a,c]
    exact ⟨rfl,fun i => (one b i).trans (one d i).symm,fun i => (one b i).trans (one d i).symm⟩
  · intro h
    have z := (h _ (legal partialOK 0)).2.1 0
    rw [starEq (by decide : 0<15)] at z
    exact Nat.zero_ne_one ((one b 0).mp (z.mpr (result tables.2.1).2))

#print axioms counterexample
end PartialBoundary
end Pending
end Envelope
