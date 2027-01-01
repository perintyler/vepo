import StairMatrix
namespace Staircase
variable {X Y : Type} {xs : List X} {ys : List Y} {a : X → Nat} {b : Y → Nat}
variable {x : X} {y : Y} {k j d : Nat}

open Shared.Profiles.Linear
open scoped Classical
variable {ps : List (X × Y)} {us : List X}

noncomputable def witnessTable (ps : List (X × Y)) : Matrix X Y :=
  fun x y => if (x,y)∈ps then 1 else 0

theorem allowed (h : matching a b xs ys d ps) :
    bounded a b xs ys d (witnessTable ps) := by
  intro i _ j _ p
  have u : (i,j)∉ps := fun m => Nat.not_le_of_gt p (h.2.2 _ m).2.2
  simp [witnessTable,u]

theorem column {i j : X} (l : (ps.map Prod.snd).Nodup)
    (p : (i,y)∈ps) (q : (j,y)∈ps) : i=j := by
  induction ps with
  | nil => contradiction
  | cons z ps ih =>
    obtain ⟨n,d⟩ := List.nodup_cons.mp l
    rcases List.mem_cons.mp p with rfl|m
    · rcases List.mem_cons.mp q with r|r
      · exact congrArg Prod.fst r.symm
      exact False.elim (n (List.mem_map.mpr ⟨_,r,rfl⟩))
    rcases List.mem_cons.mp q with rfl|r
    · exact False.elim (n (List.mem_map.mpr ⟨_,m,rfl⟩))
    exact ih d m r

theorem independence {fs : List (Feature X)} (d : us.Nodup)
    (p : ∀ x∈us, ∃ g, Span fs g ∧ ∀ z∈us, g z=unit x z) :
    us.length≤fs.length := by
  induction us generalizing fs with
  | nil => simp
  | cons x us ih =>
    obtain ⟨n,u⟩ := List.nodup_cons.mp d
    obtain ⟨g,m,e⟩ := p x (by simp)
    have r : g x≠0 := by rw [e _ (by simp)];simp [unit]
    obtain ⟨gs,l,h⟩ := drop m r
    have a := ih (fs:=gs) u (by
      intro y v
      obtain ⟨f,w,b⟩ := p y (by simp [v])
      have c : x≠y := by rintro rfl;contradiction
      exact ⟨f,h _ w (by rw [b _ (by simp)];simp [unit,c]),fun z k => b z (by simp [k])⟩)
    rw [List.length_cons]
    omega

theorem lower (h : matching a b xs ys d ps)
    (c : cost xs ys (witnessTable ps) k) : ps.length≤k := by
  obtain ⟨fs,l,q⟩ := c
  rw [← List.length_map (f:=Prod.fst) (as:=ps)]
  refine Nat.le_trans (independence h.1 ?_) l
  intro x m
  obtain ⟨⟨i,j⟩,r,rfl⟩ := List.mem_map.mp m
  obtain ⟨g,p,e⟩ := q j (h.2.2 _ r).2.1
  refine ⟨g,p,?_⟩
  intro z v
  obtain ⟨t,n,rfl⟩ := List.mem_map.mp v
  rw [e _ (h.2.2 _ n).1]
  have eq : (t.1,j)∈ps ↔ t.1=i :=
    ⟨fun s => column h.2.1 s r,fun s => s.symm ▸ r⟩
  simp [witnessTable,unit,eq]

theorem sharp (u : xs.Nodup) (v : ys.Nodup) (d : Nat) (a : X → Nat) (b : Y → Nat) :
    ∃ M, bounded a b xs ys d M ∧
      ∀ k, cost xs ys M k ↔ price a b xs ys d≤k := by
  obtain ⟨ps,h,e⟩ := pairUp u v (priceLaw.mp (Nat.le_refl (price a b xs ys d)))
  refine ⟨_,allowed h,fun k => ⟨fun m => e ▸ lower h m,?_⟩⟩
  intro l
  obtain ⟨fs,p,g⟩ := upper (allowed h)
  exact ⟨fs,Nat.le_trans p l,g⟩

#print axioms sharp
end Staircase
