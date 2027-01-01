import Integral
import Tie
namespace Envelope
namespace Cells
variable {I : Nat → Prop} {H G : Row} {c n m : Nat} {v w : Word}

theorem add : Sum H (v++w) c n ↔ ∃ j k, Sum H v c j ∧ Sum H w c k ∧ n=j+k := by
  induction v generalizing n with
  | nil => simp [Sum]
  | cons x xs ih =>
    simp only [List.cons_append,Sum,ih]
    constructor
    · rintro ⟨a,_,r,⟨b,k,s,t,e⟩,g⟩
      exact ⟨a+b,k,⟨a,b,r,s,rfl⟩,t,by omega⟩
    · rintro ⟨_,k,⟨a,b,r,s,e⟩,t,g⟩
      exact ⟨a,b+k,r,⟨b,k,s,t,rfl⟩,by omega⟩

theorem combine (p : Best H v c n) (q : Best H w c m) :
    Best H (v++w) c (n+m) := by
  refine ⟨add.mpr ⟨n,m,p.1,q.1,rfl⟩,fun d k s => ?_⟩
  obtain ⟨i,j,t,u,e⟩ := add.mp s
  have := p.2 _ _ t
  have := q.2 _ _ u
  unfold Before at *
  omega

theorem cover (h : Needed I H c) (xs : Word) :
    ∃ w, Over I w ∧ Picks H w c ∧ ∀ x ∈ xs, Active I H x c → x ∈ w := by
  induction xs with
  | nil =>
    obtain ⟨w,o,p⟩ := h
    exact ⟨w,o,p,by simp⟩
  | cons x xs ih =>
    obtain ⟨w,o,p,t⟩ := ih
    by_cases z : Active I H x c
    · obtain ⟨v,r,⟨l,m,b⟩,s⟩ := z
      obtain ⟨_,n,u⟩ := p
      refine ⟨v++w,?_,⟨by simp; omega,m+n,combine b u⟩,?_⟩
      · exact fun y e => (List.mem_append.mp e).elim (r y) (o y)
      · intro y e a
        rcases List.mem_cons.mp e with rfl|e
        · exact List.mem_append_left _ s
        · exact List.mem_append_right _ (t y e a)
    · refine ⟨w,o,p,fun y e a => ?_⟩
      rcases List.mem_cons.mp e with rfl|e
      · contradiction
      · exact t y e a

theorem greatest (h : Needed (axes v) H c) :
    ∃ w, Over (axes v) w ∧ Picks H w c ∧ ∀ x, x ∈ w ↔ Active (axes v) H x c := by
  obtain ⟨w,o,p,a⟩ := cover h v
  refine ⟨w,o,p,fun x => ⟨fun e => ⟨w,o,p,e⟩,fun z => a x ?_ z⟩⟩
  obtain ⟨_,u,_,e⟩ := z
  exact u x e

theorem minCells :
    (∃ n, normal v H x c n) ↔ ∀ G, Pure (axes v) H G → ∃ n, G x c n := by
  constructor
  · rintro ⟨_,a,_⟩ G e
    exact forced e a
  · exact fun t => t _ (valid v H)

theorem minIDs :
    (∃ x n, normal v H x c n) ↔ Needed (axes v) H c := by
  constructor
  · rintro ⟨_,_,⟨w,o,p,_⟩,_⟩
    exact ⟨w,o,p⟩
  · rintro ⟨w,o,p⟩
    have := p.1
    obtain ⟨x,m⟩ := List.exists_mem_of_ne_nil w (by intro e; simp [e] at this)
    exact ⟨x,_,⟨w,o,p,m⟩,rfl⟩

/-- The atoms that can be exchanged freely are whole candidate columns.
    Even two active input coordinates of one column can be coupled. -/
def mixed : Row := fun x c n => if x=3 then Tie.table true x c n else Tie.table false x c n

theorem notByCell :
    Pure Tie.face (Tie.table false) (Tie.table true) ∧
    Active Tie.face (Tie.table false) 3 0 ∧ Active Tie.face (Tie.table false) 4 0 ∧
    ¬ Pure Tie.face (Tie.table false) mixed := by
  have o : Over Tie.face [3,4] := by simp [Over,Tie.face]
  have p : Picks (Tie.table false) [3,4] 0 := ⟨by decide,6,Tie.tieWins false⟩
  have e := (full (Tie.bound false) (Tie.bound true) (Tie.unit false) (Tie.unit true)).mp
    Tie.identical
  refine ⟨e,⟨_,o,p,by simp⟩,⟨_,o,p,by simp⟩,fun a => ?_⟩
  have b := (a _ o (by decide) 0 6).mp (Tie.tieWins false)
  have s : Sum mixed [3,4] 0 5 :=
    ⟨2,3,by simp [mixed,Tie.table,Tie.face],
      ⟨3,0,by simp [mixed,Tie.table,Tie.face],rfl,rfl⟩,rfl⟩
  have := b.2 _ _ s
  unfold Before at this
  omega

#print axioms greatest
#print axioms minCells
#print axioms minIDs
#print axioms notByCell
end Cells
end Envelope
