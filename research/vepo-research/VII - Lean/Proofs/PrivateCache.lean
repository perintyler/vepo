import PriceReport
namespace Envelope
namespace PrivateQuery
open Copies Cells Pricing SignedFace
variable {m a i j k n x : Nat} {w : Word}

def visible (m : Nat) (x : Nat) := x ≤ m
def fee (a i x : Nat) :=
  if a=i then (if x=0 then 3 else 1) else 2

def data (m a : Nat) : Row := fun x i n =>
  0<i ∧ i≤m ∧ (x=0 ∨ x=i) ∧ n=fee a i x

def labels (m : Nat) := List.range' 1 m
def seed (i : Nat) := Seed.mk i [0,i] 4
def saved (m : Nat) := (labels m).map seed

theorem listed : i ∈ labels m ↔ 0<i ∧ i≤m := by
  simp [labels,List.mem_range']
  constructor
  · rintro ⟨_,_,_⟩;omega
  intro h
  exact ⟨i-1,by omega,by omega⟩

theorem win (a : Nat) (h : i ∈ labels m) : Best (data m a) [0,i] i 4 := by
  obtain ⟨p,q⟩ := listed.mp h
  constructor
  · simp [Sum,data,p,q,fee,Nat.ne_of_gt p]
    split <;> decide
  intro d n s
  simp [Sum,data,fee] at s
  unfold Before
  grind

theorem all (a : Nat) (h : i ∈ labels m) :
    UsesAll (visible m) (data m a) i [0,i] := by
  refine ⟨by simp [Over,visible,(listed.mp h).2],⟨by simp,4,win a h⟩,fun x b => ?_⟩
  obtain ⟨_,_,_,z,_⟩ := reached b
  simpa using z

theorem cache (m a : Nat) : Book (visible m) (data m a) (saved m) := by
  constructor
  · intro e r
    obtain ⟨i,h,rfl⟩ := List.mem_map.mp r
    exact ⟨all a h,win a h⟩
  intro x i g
  obtain ⟨_,h,l,_⟩ := reached g
  exact ⟨seed i,List.mem_map.mpr ⟨i,listed.mpr ⟨h,l⟩,rfl⟩,rfl⟩

theorem listOfOwners (m : Nat) : (retained (saved m) [0]).map Seed.label = labels m := by
  have h : retained (saved m) [0] = saved m := by
    apply List.filter_eq_self.mpr
    intro e y
    obtain ⟨i,_,rfl⟩ := List.mem_map.mp y
    simp [seed]
  rw [h]; simp [saved,List.map_map,seed,Function.comp_def]

theorem available (a : Nat) : Present (visible m) (data m a) [0] i ↔ i ∈ labels m := by
  constructor
  · intro p
    obtain ⟨_,b,c,_⟩ := reached (p 0 (by simp))
    exact listed.mpr ⟨b,c⟩
  intro h x e
  obtain rfl := List.mem_singleton.mp e
  exact ⟨[0,i],(all a h).1,by simp,(all a h).2.1⟩

theorem value (a : Nat) (h : i ∈ labels m) :
    val (data m a) [0] [] i = if a=i then 3 else 2 := by
  have e := (shortest (reached ((available a).mpr h 0 (by simp)))).1.2.2.2
  simp [val,cost,e,fee]
  split <;> decide

theorem sensitive (h : i ∈ labels m) :
    Face (visible m) (data m 0) [0] [0] [] i 2 ∧
    ¬Face (visible m) (data m i) [0] [0] [] i 2 := by
  refine ⟨⟨(available 0).mpr h,?_,?_⟩,fun e => ?_⟩
  · rw [value 0 h];simp [(Nat.ne_of_gt (listed.mp h).1).symm]
  · intro d z
    rw [value 0 ((available 0).mp z)]
    split <;> decide
  have := e.2.1
  simp [value i h] at this

#print axioms cache
#print axioms sensitive
end PrivateQuery
end Envelope
