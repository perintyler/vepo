import CutPins
namespace CutModel

def setAt (i : Nat) (b : Bool) (x : Bits) : Bits := fun j => if j=i then b else x j

def worlds : SetList → List Bits
  | [] => [fun _ => false]
  | i::is => (worlds is).map (setAt i false) ++ (worlds is).map (setAt i true)

def Pinned (D : SetList) (v x : Bits) := ∀ i∈D, x i=v i

theorem population (D : SetList) : (worlds D).length=2^D.length := by
  induction D with
  | nil => rfl
  | cons i D ih => simp [worlds,ih,Nat.pow_succ];omega

theorem coversPins (D : SetList) (x : Bits) : ∃ v∈worlds D, Pinned D v x := by
  induction D with
  | nil => exact ⟨_,List.mem_singleton.mpr rfl,by simp [Pinned]⟩
  | cons i D ih =>
    obtain ⟨v,m,h⟩ := ih
    refine ⟨setAt i (x i) v,?_,?_⟩
    · rw [worlds,List.mem_append]
      cases x i
      · exact .inl (List.mem_map_of_mem m)
      exact .inr (List.mem_map_of_mem m)
    intro j u
    by_cases e : j=i
    · simp [setAt,e]
    exact (h j ((List.mem_cons.mp u).resolve_left e)).trans (by simp [setAt,e])

open Classical in
noncomputable def mass (xs : List Bits) (P : Bits → Prop) :=
  (xs.filter fun x => decide (P x)).length

theorem massStep (i : Nat) (is : SetList) (P : Bits → Prop) :
    mass (worlds (i::is)) P =
    mass (worlds is) (fun x => P (setAt i false x)) +
    mass (worlds is) (fun x => P (setAt i true x)) := by
  simp [worlds,mass,List.filter_map,Function.comp_def]

theorem hit (i : Nat) (D : SetList) (v : Bits) (b : Bool) :
    (fun x => Pinned D v (setAt i b x)) =
    fun x => (i∈D → b=v i) ∧ Pinned (D.filter (· != i)) v x := by
  funext x
  apply propext
  simp only [Pinned,setAt,List.mem_filter,bne_iff_ne]
  grind

#print axioms coversPins
end CutModel
