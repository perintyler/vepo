import Std
namespace Exterior
variable {n d m i j k : Nat}

abbrev Vec := Nat → Int
def zero : Vec := fun _ => 0
def plus (u v : Vec) : Vec := fun i => u i + v i
def scale (a : Int) (u : Vec) : Vec := fun i => a * u i
def neg (u : Vec) : Vec := fun i => -u i
def tail (v : Vec) : Vec := fun i => v (i+1)
def lo (v : Vec) : Vec := fun i => v (2*i)
def hi (v : Vec) : Vec := fun i => v (2*i+1)
def join (u v : Vec) : Vec := fun i => if i%2=0 then u (i/2) else v (i/2)

theorem low (u v : Vec) : lo (join u v) = u := by
  funext i
  simp [lo,join,show 2*i%2=0 by omega,show 2*i/2=i by omega]

theorem high (u v : Vec) : hi (join u v) = v := by
  funext i
  simp [hi,join,show (2*i+1)/2=i by omega]

theorem both {u v : Vec} (a : lo u = lo v) (b : hi u = hi v) : u=v := by
  funext i
  have f := congrFun a (i/2)
  have g := congrFun b (i/2)
  unfold lo at f
  unfold hi at g
  rcases (show i=2*(i/2) ∨ i=2*(i/2)+1 by omega) with e|e
  · exact (congrArg u e).trans (f.trans (congrArg v e).symm)
  exact (congrArg u e).trans (g.trans (congrArg v e).symm)

def wedge : Nat → Vec → Vec → Vec
  | 0,_,_ => zero
  | n+1,x,f => join (wedge n (tail x) (lo f))
    (plus (scale (x 0) (lo f)) (neg (wedge n (tail x) (hi f))))

def contract : Nat → Vec → Vec → Vec
  | 0,_,_ => zero
  | n+1,x,f => join (plus (contract n (tail x) (lo f)) (scale (x 0) (hi f)))
    (neg (contract n (tail x) (hi f)))

def dot : Nat → Vec → Vec → Int
  | 0,_,_ => 0
  | n+1,x,y => x 0*y 0 + dot n (tail x) (tail y)

def inner : Nat → Vec → Vec → Int
  | 0,f,g => f 0*g 0
  | n+1,f,g => inner n (lo f) (lo g) + inner n (hi f) (hi g)

def base : Nat → Vec
  | 0 => fun _ => 1
  | n+1 => join (base n) zero

def blade (n : Nat) : List Vec → Vec
  | [] => base n
  | x::xs => wedge n x (blade n xs)

def det (n : Nat) (rs : List Vec) := blade n rs (2^n-1)

#print axioms both

end Exterior
