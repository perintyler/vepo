import ReverseOrder
namespace Windows
open Obstructions

abbrev System := Mask → Prop
def Robust (F : System) (w : Nat → Nat) (k g : Nat) :=
  ∀ e, cost w e k < g → F e

def Local (F : System) (k : Nat) :=
  ∀ e f, (∀ i, i < k → e i → f i) → F f → F e

/-- F e means success after losing e. A color gets one seat in each
    slot assigned to it, regardless of how many queries it serves there. -/
def Packs (F : System) (w : Nat → Nat) (k g : Nat) :=
  ∃ (e : Fin g → Mask) (seat : Fin g → Nat → Nat), (∀ a, F (e a)) ∧
    (∀ a i, i < k → ¬ e a i → seat a i < w i) ∧
    ∀ a b i, i < k → ¬ e a i → ¬ e b i → seat a i = seat b i → a=b

variable {k g : Nat} {F : System} {w : Nat → Nat}

theorem mono {i j : Nat} {e : Mask} (l : i ≤ j) : cost w e i ≤ cost w e j := by
  induction l with
  | refl => exact Nat.le_refl _
  | step _ ih => rw [cost]; omega

theorem room {i j s : Nat} {e : Mask} (l : i < j) (h : e i) (b : s < w i) :
    cost w e i + s < cost w e j := by
  have m := mono (w:=w) (e:=e) (i:=i+1) (j:=j) l
  rw [cost] at m
  simp only [h,↓reduceIte] at m
  omega

theorem inject {n : Nat} (f : Fin g → Nat) (b : ∀ a, f a < n)
    (h : ∀ a c, f a = f c → a=c) : g ≤ n := by
  have nd : ((List.finRange g).map f).Nodup :=
    List.Pairwise.map _ (fun a c l e => l (h a c e)) (List.nodup_finRange g)
  have s : (List.finRange g).map f ⊆ List.range n := by
    intro i m
    obtain ⟨a,_,rfl⟩ := List.mem_map.mp m
    exact List.mem_range.mpr (b a)
  simpa using nd.length_le_of_subset s

theorem upper (loc : Local F k) (p : Packs F w k g) : Robust F w k g := by
  obtain ⟨e,s,v,b,distinct⟩ := p
  intro d price
  apply Classical.byContradiction
  intro no
  have ex (a : Fin g) : ∃ i, i < k ∧ d i ∧ ¬ e a i := by
    apply Classical.byContradiction
    intro miss
    exact no (loc d (e a) (fun i l y =>
      Classical.byContradiction (fun n => miss ⟨i,l,y,n⟩)) (v a))
  let u a := Classical.choose (ex a)
  have hit (a : Fin g) : u a < k ∧ d (u a) ∧ ¬ e a (u a) := Classical.choose_spec (ex a)
  have sep (a c : Fin g) (l : u a < u c) : cost w d (u a) + s a (u a) < cost w d (u c) :=
    room l (hit a).2.1 (b a _ (hit a).1 (hit a).2.2)
  have low := inject (n:=cost w d k) (fun a => cost w d (u a) + s a (u a))
    (fun a => room (hit a).1 (hit a).2.1 (b a _ (hit a).1 (hit a).2.2)) (by
      intro a c eq
      have same : u a = u c := by
        have := sep a c
        have := sep c a
        omega
      have m := (hit a).2.2
      rw [same] at m eq
      exact distinct a c _ (hit c).1 m (hit c).2.2 (by omega))
  omega

#print axioms upper
end Windows
