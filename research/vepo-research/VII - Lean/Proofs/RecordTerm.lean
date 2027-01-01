import RecordBasis
namespace CutModel
namespace Records

structure Doc where
  i : Nat
  j : Nat
  t : Target

def project (w : Doc) : File := ⟨w.i,w.j,fun x y => rate w.t x y⟩
def read (ds : List Doc) := ds.map project
def total (ds : List Doc) := price (read ds)

def minus (i j : Nat) : List Doc :=
  [⟨i,j,.reverse⟩,⟨i,i,.left⟩,⟨j,j,.left⟩,⟨j,j,.left⟩]
def plus (i j : Nat) : List Doc := [⟨i,j,.marker⟩]

def prod (i j : Nat) (x : Bits) : Int := if x i && x j then 1 else 0

theorem positive (i j : Nat) (x : Bits) :
    total (plus i j) x=4+2*prod i j x := by
  simp only [total,read,plus,List.map_cons,List.map_nil,price,project,prod]
  cases x i <;> cases x j <;> decide

theorem negative (i j : Nat) (x : Bits) :
    total (minus i j) x=21-2*prod i j x := by
  simp only [total,read,minus,List.map_cons,List.map_nil,price,project,prod]
  cases x i <;> cases x j <;> decide

theorem append (ds es : List Doc) (x : Bits) :
    total (ds++es) x=total ds x+total es x := by
  unfold total read
  rw [List.map_append,Selector.add]

def copies (ds : List Doc) : Nat → List Doc
  | 0 => []
  | n+1 => ds++copies ds n

theorem repeatCost (ds : List Doc) (x : Bits) (n : Nat) :
    total (copies ds n) x=n*total ds x := by
  induction n with
  | zero => simp [copies,total,read,price]
  | succ n ih => rw [copies,append,ih,Int.natCast_succ,Int.add_mul,Int.one_mul,Int.add_comm]

def term (i j : Nat) (c : Int) :=
  copies (plus i j) c.toNat ++ copies (minus i j) (-c).toNat

def shift (c : Int) : Int := 4*c.toNat+21*(-c).toNat

theorem weighted (i j : Nat) (c : Int) (x : Bits) :
    total (term i j c) x=shift c+2*(c*prod i j x) := by
  rw [term,append,repeatCost,repeatCost,positive,negative,shift,prod]
  split <;> simp <;> omega

#print axioms weighted
end Records
end CutModel
