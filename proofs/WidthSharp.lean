import WidthHistory
namespace Envelope
namespace Width
namespace Sharp
open Winners Copies Duel Duel.Data
variable {r i j n : Nat} {w : Word}

def sources (r : Nat) := (List.range r).map fun i => r+1+i
def allowed (r : Nat) : Table := fun x i => if x=r+1+i then none else some 1
def old (r : Nat) := row (sources r) (List.range r) (allowed r)
def extra (r : Nat) := row (sources r) (List.range (r+1)) (allowed r)

theorem member {x : Nat} : x ∈ sources r ↔ ∃ i, i<r ∧ r+1+i=x := by
  simp [sources]

theorem raised (h : old r i j n) : extra r i j n := by
  simp [old,row,restrict] at h
  simp [extra,row,restrict]
  exact ⟨h.1,by omega,h.2.2⟩

theorem constantCost (h : Sum (extra r) w i n) : n=w.length := by
  induction w generalizing n with
  | nil => exact h
  | cons x w ih =>
    obtain ⟨a,b,⟨_,t⟩,s,e⟩ := h
    have := ih s
    simp [restrict,allowed] at t
    rw [List.length_cons]
    omega

theorem make (R : Row) (a : ∀ x ∈ w, R x i 1) : Sum R w i w.length := by
  induction w with
  | nil => rfl
  | cons x w ih =>
    exact ⟨_,_,a x (by simp),ih (fun _ m => a _ (List.mem_cons_of_mem _ m)),by simp [Nat.add_comm]⟩

theorem monotone (s : Sum (old r) w i n) : Sum (extra r) w i n := by
  induction w generalizing n with
  | nil => exact s
  | cons x w ih =>
    obtain ⟨a,b,h,t,e⟩ := s
    exact ⟨a,b,raised h,ih t,e⟩

theorem forward (w : Word) : Improves (old r) (extra r) w :=
  fun i n s => ⟨i,n,monotone s,.inr ⟨rfl,Nat.le_refl _⟩⟩

theorem previous {k : Nat} (l : k<r) :
    UpTo (visible (sources r)) (extra r) (old r) k := by
  rintro w o len ⟨s,t,g⟩ i n h
  have a := constantCost h
  have u : ∃ j, j<r ∧ r+1+j ∉ w := by
    apply Classical.byContradiction
    intro no
    have b : sources r ⊆ s := by
      intro x e
      obtain ⟨j,p,rfl⟩ := member.mp e
      exact t (Classical.byContradiction (fun f => no ⟨j,p,f⟩))
    have z : (sources r).Nodup :=
      List.nodup_range.map (fun i => r+1+i) (fun _ _ e f => e (Nat.add_left_cancel f))
    have := z.length_le_of_subset b
    simp [sources] at this
    omega
  have y : i < r ∨ i = r := by
    obtain ⟨x,m⟩ := List.exists_mem_of_ne_nil w (by intro e;subst w;simp at len)
    obtain ⟨_,_,b⟩ := common h x m
    simp [restrict] at b
    omega
  rcases y with y|rfl
  · refine ⟨i,w.length,make _ ?_,.inr ⟨a.symm,Nat.le_refl _⟩⟩
    intro x m
    obtain ⟨_,_,b⟩ := common h x m
    simp [restrict,allowed] at b
    simp [old,row,restrict,y,allowed,b.2.1]
    exact o x m
  obtain ⟨j,p,b⟩ := u
  refine ⟨j,w.length,make _ ?_,.inr ⟨a.symm,by omega⟩⟩
  intro x m
  have ne : x≠i+1+j := fun e => b (e ▸ m)
  simp [old,row,restrict,allowed,p,ne]
  exact o x m

theorem fails (l : 0<r) :
    ¬NoWin (visible (sources r)) (extra r) (old r) := by
  intro z
  let v := sources r ++ sources r
  have o : Over (visible (sources r)) v := by simp [Over,v,visible]
  have t : 2 ≤ v.length := by simp [v,sources];omega
  have h : Sum (extra r) v r v.length := by
    apply make
    intro x m
    have p := o x m
    obtain ⟨i,e,rfl⟩ := member.mp p
    simp [extra,row,restrict,allowed,show i≠r by omega]
    exact p
  obtain ⟨j,n,s,_⟩ := directional.mp z v o t _ _ h
  obtain ⟨x,m⟩ := List.exists_mem_of_ne_nil v (by intro e;rw [e] at t;contradiction)
  obtain ⟨_,_,b⟩ := common s x m
  simp [restrict] at b
  have f : r+1+j ∈ v := List.mem_append_left _ (member.mpr ⟨j,b.1,rfl⟩)
  obtain ⟨_,_,c⟩ := common s _ f
  simp [restrict,allowed] at c

theorem reach : Leaves.ReachEq (visible (sources r)) (extra r) (old r) := by
  intro x y _ e
  obtain ⟨i,g,rfl⟩ := member.mp e
  simp [Reach,extra,old,row,restrict,show ¬r+1+i < r+1 by omega,show ¬r+1+i < r by omega]

theorem sharp {k : Nat} (l : k<r) :
    Leaves.ReachEq (visible (sources r)) (extra r) (old r) ∧
    UpTo (visible (sources r)) (extra r) (old r) k ∧
    (∀ w, Improves (old r) (extra r) w) ∧
    ¬Substitutable (visible (sources r)) (extra r) (old r) := by
  refine ⟨reach,previous l,forward,fun a => ?_⟩
  have e := (Duel.history (bounded (.inl rfl)) (bounded (.inr rfl))).mp a
  exact fails (by omega : 0<r) (pureLaw.mp e.2).1

#print axioms sharp
#print axioms previous
#print axioms fails
end Sharp
end Width
end Envelope
