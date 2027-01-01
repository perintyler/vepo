import CopyOptimal
namespace CutModel
namespace Transport
open Allocation Records Copies

def values (n : Nat) := (List.range (4*n+1)).map fun (i : Nat) => (i : Int)-2*n

def options (n : Nat) := (values n).flatMap fun x => (values n).map fun y => (x,y)

def accepts (vs : List Nat) (e : Lot) (es : List Lot) (v : Volume) (p : Int × Int) :=
  decide (need p.1 p.2 e.w≤e.n) &&
  decide (0≤(decideBudget vs es (pay v e p.1 p.2)).margin)

theorem inside (x : Int) (n : Nat) (l : -2*(n : Int)≤x) (u : x≤2*n) : x∈values n := by
  rw [values,List.mem_map]
  exact ⟨(x+2*n).toNat,by rw [List.mem_range];omega,by omega⟩

theorem present (n : Nat) (x y w : Int) (p : fits n x y w) : (x,y)∈options n := by
  simp only [fits,band] at p
  exact List.mem_flatMap.mpr ⟨x,inside _ _ (by omega) (by omega),
    List.mem_map.mpr ⟨y,inside _ _ (by omega) (by omega),rfl⟩⟩

theorem unchanged (vs : List Nat) (v : Volume) (e : Lot)
    (h : e.i∈vs ∧ e.j∈vs) (c : ∀ i, i∉vs → v i=0) (x y : Int) :
    ∀ i, i∉vs → pay v e x y i=0 := by
  intro i m
  have a : i≠e.i := by rintro rfl;exact m h.1
  have b : i≠e.j := by rintro rfl;exact m h.2
  simp [pay,c i m,amount,a,b]

theorem acceptsLaw (vs : List Nat) (e : Lot) (es : List Lot) (v : Volume) (x y : Int)
    (a : vs.Nodup) (h : domain vs (e::es)) (c : ∀ i, i∉vs → v i=0) :
    accepts vs e es v (x,y)=true ↔ fits e.n x y e.w ∧ plan es (pay v e x y) := by
  have z : domain vs es := fun _ m => h _ (by simp [m])
  have u := unchanged _ _ _ (h e (by simp)).2 c x y
  simp only [accepts,Bool.and_eq_true,decide_eq_true_eq,← minimal,← singleCut _ es _ a z u]
  constructor
  · rintro ⟨p,bs,d⟩
    exact ⟨p,Allocation.decode _ _ _ d⟩
  rintro ⟨p,d⟩
  obtain ⟨bs,r,_⟩ := writeFiles _ _ d
  exact ⟨p,bs,r⟩

#print axioms acceptsLaw
end Transport
end CutModel
