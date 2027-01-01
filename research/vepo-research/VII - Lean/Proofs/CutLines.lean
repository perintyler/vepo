import CutPins
import LineCost
namespace CutModel

def line (e : Pair) : File := ⟨e.1,e.2,fun a b => Pins.Lines.price a b⟩
def layout (G : List Pair) := G.map line

theorem recordPrice (G : List Pair) (x : Bits) :
    price (layout G) x=(Pins.Lines.total x G : Int) := by
  unfold layout Pins.Lines.total
  induction G with
  | nil => rfl
  | cons e G ih =>
    rw [List.map_cons,List.map_cons,price,List.sum_cons,Int.natCast_add,ih]
    rfl

theorem interaction (G : List Pair) (p : Pair) :
    delta (group (layout G) p)=4*((G.map (fun e => key (line e))).count p : Int) := by
  induction G with
  | nil => simp [layout,delta,group]
  | cons e G ih =>
    rw [List.map_cons,List.count_cons]
    rw [show layout (e::G)=line e::layout G from rfl]
    unfold delta at *
    simp only [group]
    by_cases h : key (line e)=p
    · simp [h,atKey,line,Pins.Lines.price] at *
      omega
    simp [h] at *
    omega

theorem lineSigns (G : List Pair) (i j : Nat) (b : Bool) :
    signs (layout G) i j b ↔
      (∃ e∈G, key (line e)=(i,j)) ∧ i≠j ∧ b=true := by
  have u : (i,j)∈keys (layout G) ↔ ∃ e∈G, key (line e)=(i,j) := by
    simp [keys,layout]
  have v (a : ∃ e∈G, key (line e)=(i,j)) :
      0<delta (group (layout G) (i,j)) := by
    rw [interaction]
    have z := List.count_pos_iff.mpr
      (show (i,j)∈G.map (fun e => key (line e)) from List.mem_map.mpr a)
    omega
  unfold signs
  rw [u]
  by_cases h : ∃ e∈G, key (line e)=(i,j)
  · have := v h
    simp [h,this,Int.ne_of_gt this]
  simp [h]

def Bipartite (G : List Pair) (D : SetList) :=
  ∃ s : Bits, ∀ e∈G, e.1≠e.2 → e.1∉D → e.2∉D → s e.1≠s e.2

theorem lineKey (e : Pair) :
    key (line e)=e ∨ key (line e)=(e.2,e.1) := by
  rcases Nat.le_total e.1 e.2 with a|a
  · left
    simp [key,line,Nat.min_eq_left a,Nat.max_eq_right a]
  right
  simp [key,line,Nat.min_eq_right a,Nat.max_eq_left a]

#print axioms lineSigns
end CutModel
