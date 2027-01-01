import FirstCollision
import Cache
namespace Occupancy
namespace Batch
variable {X Y : Type} {n k b : Nat}

def add : List X → (X → Int) → Int
  | [],_ => 0
  | x::xs,f => f x+add xs f

theorem addExt {xs : List X} {f g : X → Int} (e : ∀ x∈xs, f x=g x) :
    add xs f=add xs g := by
  induction xs with
  | nil => rfl
  | cons x xs ih => rw [add,add,e _ (by simp),ih (fun y m => e y (by simp [m]))]

theorem constant (xs : List X) (a : Int) : add xs (fun _ => a)=(xs.length:Int)*a := by
  induction xs <;> simp_all [add,Int.add_mul,Int.add_comm]

theorem addBoth (xs : List X) (f g : X → Int) :
    add xs (fun x => f x+g x)=add xs f+add xs g := by
  induction xs <;> simp_all only [add] <;> omega

theorem addSub (xs : List X) (f g : X → Int) :
    add xs (fun x => f x-g x)=add xs f-add xs g := by
  induction xs <;> simp_all only [add] <;> omega

theorem exchange (xs : List X) (ys : List Y) (f : X → Y → Int) :
    add xs (fun x => add ys (f x))=add ys (fun y => add xs (fun x => f x y)) := by
  induction xs with
  | nil => simp [add,constant]
  | cons x xs ih =>
    simp only [add,ih]
    exact (addBoth ys (f x) (fun y => add xs (fun t => f t y))).symm

def draws (xs : List X) : Nat → List (List X)
  | 0 => [[]]
  | n+1 => xs.flatMap (fun x => (draws xs n).map (x::·))

theorem factor (xs : List X) (n : Nat) (f : List X → Int) :
    add (draws xs (n+1)) f=add xs (fun x => add (draws xs n) (fun ys => f (x::ys))) := by
  have a (l r : List (List X)) : add (l++r) f=add l f+add r f := by
    induction l <;> simp_all only [add,List.nil_append,List.cons_append] <;> omega
  have m (x : X) (l : List (List X)) : add (l.map (x::·)) f=add l (fun ys => f (x::ys)) := by
    induction l <;> simp_all [add]
  rw [draws]
  generalize draws xs n=ys
  induction xs <;> simp_all only [List.flatMap_nil,List.flatMap_cons,add]

theorem population (xs : List X) (b : Nat) :
    add (draws xs b) (fun _ => 1)=(xs.length:Int)^b := by
  induction b with
  | zero => rfl
  | succ b ih => rw [factor]; simp only [ih,constant,Int.pow_succ,Int.mul_comm]

variable [DecidableEq X]
def miss (a : X) (ys : List X) : Int := if a∈ys then 0 else 1

theorem absent (xs : List X) (a : X) (b : Nat) :
    add (draws xs b) (miss a)=((xs.length:Int)-xs.count a)^b := by
  have calcStep (r : Int) (l : List X) :
      add l (fun x => if a=x then 0 else r)=((l.length:Int)-l.count a)*r := by
    induction l with
    | nil => simp [add]
    | cons x l ih =>
      by_cases e : a=x
      · subst x; simp [add,ih]; grind
      · simp [add,e,Ne.symm e,ih]; grind
  induction b with
  | zero => simp [draws,add,miss]
  | succ b ih =>
    rw [factor,Int.pow_succ,Int.mul_comm,← calcStep]
    apply addExt
    intro x _
    by_cases e : a=x
    · simp [miss,e,constant]
    · simp [miss,e] at ih ⊢
      exact ih
#print axioms absent
end Batch
end Occupancy
