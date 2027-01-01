import BalancedMenu
namespace Occupancy
namespace BinaryMenu
def mark (a b : Nat) : Word :=
  List.replicate a false ++ true::List.replicate b false

def code (n W x : Nat) := mark (n+x) (n+W-x)

def menus (W : Nat) : Nat → List Nat → List Word
  | _,[] => []
  | i,x::xs => mark (xs.length+1+x) (i+1+W-x)::menus W (i+1) xs

theorem aligned {xs : List Nat} {W : Nat} (a : ∀ x∈xs, x≤W) (i : Nat) :
    (menus W i xs).length=xs.length ∧ Long (menus W i xs) (i+xs.length+W+1) := by
  induction xs generalizing i with
  | nil => simp [menus,Long]
  | cons x xs ih =>
    obtain ⟨e,t⟩ := ih (fun y m => a y (by simp [m])) (i+1)
    have u := a x (by simp)
    rw [menus,List.length_cons,e,List.length_cons]
    refine ⟨rfl,List.forall_mem_cons.mpr ⟨?_,?_⟩⟩
    · simp [mark]; omega
    · rw [show i+(xs.length+1)+W+1=i+1+xs.length+W+1 by omega]
      exact t

theorem spell {xs : List Nat} {W : Nat} (a : ∀ x∈xs, x≤W) (i : Nat) :
    run (menus W i xs) (xs.length+(i+xs.length+W+1))=
      xs.map (fun x => mark (xs.length+x) (i+xs.length+W-x)) := by
  induction xs generalizing i with
  | nil => simp [run,menus,all]
  | cons x xs ih =>
    have p : ∀ y∈xs, y≤W := fun y m => a y (by simp [m])
    have u := a x (by simp)
    obtain ⟨l,t⟩ := aligned p (i+1)
    have h : (mark (xs.length+1+x) (i+1+W-x)).length=(i+1+xs.length+W+1)+1 := by
      simp [mark]; omega
    rw [menus,List.length_cons,List.map_cons]
    have step := single (by omega) h t
    rw [List.length_cons,l] at step
    rw [show i+(xs.length+1)=i+1+xs.length by omega,step,ih p,List.map_map]
    apply List.cons.injEq _ _ _ _ |>.mpr
    constructor
    · simp only [mark,List.append_assoc,List.cons_append,List.replicate_append_replicate]
      rw [show i+1+W-x+xs.length=i+1+xs.length+W-x by omega]
    · apply congrArg (fun f => xs.map f)
      funext y
      simp only [Function.comp_apply,mark,show xs.length+1+y=xs.length+y+1 by omega,
        List.replicate_succ (n:=xs.length+y),List.cons_append]

theorem representation {xs : List Nat} {W : Nat} (a : ∀ x∈xs, x≤W) :
    run (menus W 0 xs) (xs.length+(xs.length+W+1))=xs.map (code xs.length W) := by
  have h := spell a 0
  simp only [Nat.zero_add] at h
  exact h

theorem inject (n W x y : Nat) : code n W x=code n W y ↔ x=y := by
  refine ⟨?_,fun e => e ▸ rfl⟩
  intro h
  have e := congrArg (fun w => (List.takeWhile (fun b => !b) w).length) h
  simpa [code,mark,List.takeWhile_append,List.takeWhile_replicate] using e
#print axioms representation
#print axioms inject
end BinaryMenu
end Occupancy
