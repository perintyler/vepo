import BinaryDAG
namespace Envelope
namespace Binary
open Copies Length Competition
variable {H G : Row} {I : Nat → Prop} {w v s : Word} {i j x n p q d B : Nat}

theorem cells (a : x<d) (l : j≤d) :
    table p d true x (d+j) n ↔ cell p d x j true n := by
  constructor
  · rintro ⟨_,⟨_,_⟩|⟨_,_⟩|⟨y,e,h⟩⟩
    · omega
    · omega
    rwa [show j=y by omega]
  exact fun t => ⟨a,.inr (.inr ⟨j,rfl,t⟩)⟩

theorem uniqueCost (a : x<d) (t : cell p d x j true n) :
    dist (table p d true) x (d+j) = n := by
  have h := bounds t
  apply Prefix.distIs ((cells a h.1).mpr t)
  intro k u
  have z := (cells a h.1).mp u
  unfold cell at *
  grind

theorem starSum (p : Nat) (o : Over (· < d) w) :
    cost (table p d true) w (2*d) = w.length + tally w p := by
  induction w with
  | nil => rfl
  | cons x w ih =>
    have h := o x (by simp)
    have e := ih (fun _ a => o _ (List.mem_cons_of_mem _ a))
    have z : cell p d x d true (if x<p then 2 else 1) := .inl ⟨rfl,rfl,rfl⟩
    have y := uniqueCost h z
    rw [show d+d=2*d by omega] at y
    change dist _ x _ + cost (table p d true) w (2*d) = w.length+1+_
    rw [y,e]
    unfold tally
    by_cases v : x<p <;> simp [v] <;> omega

theorem rivalSum (o : Over (· < d) w) (a : j<d)
    (t : Common (table p d true) w (d+j)) :
    cost (table p d true) w (d+j) = w.length + w.count j := by
  induction w with
  | nil => rfl
  | cons x w ih =>
    have h := o x (by simp)
    have e := ih (fun _ u => o _ (List.mem_cons_of_mem _ u))
      (fun _ u => t _ (List.mem_cons_of_mem _ u))
    obtain ⟨n,k⟩ := t x (by simp)
    have z := (cells h (Nat.le_of_lt a)).mp k
    have y := uniqueCost h z
    change dist _ x _ + cost (table p d true) w (d+j) = w.length+1+_
    rw [y,e,List.count_cons]
    simp only [beq_iff_eq]
    unfold cell at z;grind

def Need (p d : Nat) (w : Word) :=
  ∀ j, j<d → (if j<p then 0 else tally w p) < w.count j

theorem necessary (o : Over (· < d) w) (h : Picks (table p d true) w (2*d)) :
    Need p d w := by
  intro j a
  by_cases e : j<p ∧ j ∈ w
  · rw [ite_eq_left e.1];exact List.count_pos_iff.mpr e.2
  have f : Common (table p d true) w (d+j) := by
    intro x m
    exact ⟨_,(cells (o _ m) (Nat.le_of_lt a)).mpr
      (.inr ⟨a,fun b z => e ⟨b,z ▸ m⟩,rfl⟩)⟩
  have z := ((pick h.1).mp h).2 _ f
  rw [starSum p o,rivalSum o a f] at z
  unfold Before at z
  split <;> omega

theorem covers (h : Need p d w) (a : x<d) : x ∈ w :=
  List.count_pos_iff.mp (Nat.lt_of_le_of_lt (Nat.zero_le _) (h x a))

theorem wins (l : 2 ≤ d) (o : Over (· < d) w) (h : Need p d w) :
    Picks (table p d true) w (2*d) := by
  have m := covers (x:=0) h (by omega)
  have r := covers (x:=1) h (by omega)
  have f := size (s:=w) ⟨0,m,1,r,by omega⟩
  refine (pick f).mpr ⟨fun x t => ⟨_,o x t,.inr (.inr ⟨d,by omega,.inl ⟨rfl,rfl,rfl⟩⟩)⟩,?_⟩
  intro c t
  obtain ⟨n,_,(⟨e,_⟩|⟨e,_⟩|⟨j,rfl,z⟩)⟩ := t 0 m
  · obtain ⟨k,g⟩ := t 1 r
    have := fromInput g (by omega)
    omega
  · obtain ⟨k,g⟩ := t 1 r
    rw [e] at g
    have := fromPrivate g
    omega
  have b := bounds z
  by_cases u : j=d
  · rw [show d+j=2*d by omega]
    exact .inr ⟨rfl,Nat.le_refl _⟩
  have a : j<d := by omega
  have wj := covers h a
  obtain ⟨k,g⟩ := t j wj
  have v := (cells a b.1).mp g
  have ge : ¬j<p := by unfold cell at v;grind
  have y := h j a
  rw [ite_eq_right ge] at y
  rw [starSum p o,rivalSum o a t]
  left;omega

#print axioms necessary
#print axioms wins

end Binary
end Envelope
