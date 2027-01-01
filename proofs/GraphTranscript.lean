import GraphScores
namespace Envelope
namespace QueryDAG
open Copies Pricing SignedFace Cells
variable {m a j x y z i k n : Nat} {w : Word}

def reply (m a : Nat) (w : Word) : Scalar.Reply :=
  fun j n => 2 ≤ w.length ∧ Best (row m a) w j n
def totals (m a : Nat) (w : Word) (n : Nat) := ∃ j, reply m a w j n

theorem visible (p : Best (row m a) w j n) : Over (vis m) w := by
  intro x t
  obtain ⟨_,h,_⟩ := common p.1 _ t
  exact h

theorem single (a : Nat) (l : vis m x) (b : x ∈ w) (f : ∀ y ∈ w, y=x) :
    Best (row m a) w x 0 := by
  constructor
  · clear b
    induction w with
    | nil => rfl
    | cons y w ih =>
      obtain rfl := f y (by simp)
      exact ⟨0,0,(unit m a).refl _ l,ih (fun _ p => f _ (List.mem_cons_of_mem _ p)),rfl⟩
  intro j n s
  rcases Nat.eq_zero_or_pos n with rfl|e
  · obtain ⟨k,t,z⟩ := site s b
    have := (unit m a).zero x j ((show k=0 by omega) ▸ t)
    exact .inr ⟨rfl,Nat.le_of_eq this⟩
  exact .inl e

theorem base (a : Nat) (o : Over (vis m) w) (l : 2≤w.length) (d : ¬Mixed w) :
    ∃ j, Best (row m a) w j 0 := by
  obtain ⟨x,t⟩ := List.exists_mem_of_ne_nil w (fun z => by simp [z] at l)
  exact ⟨x,single a (o x t) t (fun y h => Classical.byContradiction fun e => d ⟨y,h,x,t,e⟩)⟩

theorem scalar (m a : Nat) : totals m a = totals m 0 := by
  suffices f : ∀ a b w n, totals m a w n → totals m b w n by
    funext w n; exact propext ⟨f _ _ _ _,f _ _ _ _⟩
  rintro a b w n ⟨j,l,p⟩
  have o := visible p
  by_cases d : Mixed w
  · obtain ⟨i,rfl⟩ := shared d p.1
    obtain ⟨k,t,rfl⟩ := down o p
    have h : Scalar.totals m a (project m w) k := ⟨by simpa [project] using l,i,t⟩
    rw [(Scalar.sameTotals m a).trans (Scalar.sameTotals m b).symm] at h
    obtain ⟨_,i,y⟩ := h
    exact ⟨_,l,raise o d y⟩
  obtain ⟨_,t⟩ := base a o l d
  obtain ⟨_,rfl⟩ := unique p t
  obtain ⟨_,v⟩ := base b o l d
  exact ⟨_,l,v⟩

theorem insulated (h : Scalar.reply m 0 (project m w) = Scalar.reply m a (project m w)) :
    reply m 0 w = reply m a w := by
  funext j n
  apply propext
  suffices f : ∀ i k, Scalar.reply m i (project m w) = Scalar.reply m k (project m w) →
      reply m i w j n → reply m k w j n from ⟨f 0 a h,f a 0 h.symm⟩
  rintro i k z ⟨l,p⟩
  have o := visible p
  by_cases d : Mixed w
  · obtain ⟨r,rfl⟩ := shared d p.1
    obtain ⟨s,t,rfl⟩ := down o p
    have y : Scalar.reply m i (project m w) r s := ⟨by simpa [project] using l,t⟩
    rw [z] at y
    exact ⟨l,raise o d y.2⟩
  obtain ⟨x,r⟩ := List.exists_mem_of_ne_nil w (fun e => by simp [e] at l)
  have y : ∀ a, Best (row m a) w x 0 := fun a => single a (o x r) r
    (fun y b => Classical.byContradiction fun e => d ⟨y,b,x,r,e⟩)
  obtain ⟨rfl,rfl⟩ := unique p (y i)
  exact ⟨l,y k⟩

#print axioms scalar
#print axioms insulated
end QueryDAG
end Envelope
