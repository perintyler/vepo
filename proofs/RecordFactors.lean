import RecordSharp
namespace CutModel
namespace Parity
open Records

abbrev Factor := Pair × Int

def atoms (f : File) : List Factor :=
  [((f.i,f.i),first f.tab),((f.j,f.j),second f.tab),(key f,delta f.tab)]

def factors (fs : List File) := fs.flatMap atoms

def weight (ts : List Factor) (p : Pair) : Int :=
  match ts with
  | [] => 0
  | (q,c)::rs => (if q=p then c else 0)+weight rs p

def basis (ts : List Factor) := (ts.map Prod.fst).eraseDups

def monomial (ts : List Factor) (p : Pair) : Table :=
  fun a b => if a && b then weight ts p else 0

def terms (ts : List Factor) (x : Bits) : Int :=
  match ts with
  | [] => 0
  | (p,c)::rs => c*prod p.1 p.2 x+terms rs x

theorem splitSum (ts rs : List Factor) (x : Bits) :
    terms (ts++rs) x=terms ts x+terms rs x := by
  induction ts with
  | nil => simp [terms]
  | cons t ts ih => rw [List.cons_append,terms,terms,ih,Int.add_assoc]

theorem flip (f : File) (x : Bits) : prod (key f).1 (key f).2 x=prod f.i f.j x := by
  rcases Nat.le_total f.i f.j with a|a
  · simp [key,Nat.min_eq_left a,Nat.max_eq_right a]
  simp [key,Nat.min_eq_right a,Nat.max_eq_left a,prod,Bool.and_comm]

theorem one (f : File) (x : Bits) :
    f.tab (x f.i) (x f.j)=f.tab false false+terms (atoms f) x := by
  rw [polynomial]
  simp only [atoms,terms,flip]
  omega

theorem expansion (fs : List File) (x : Bits) :
    price fs x=price fs Flow.probe+terms (factors fs) x := by
  induction fs with
  | nil => simp [factors,price,terms]
  | cons f fs ih =>
    rw [price,price,one f x,ih,show factors (f::fs)=atoms f++factors fs by
      simp [factors],splitSum]
    unfold Flow.probe
    omega

theorem sorted (fs : List File) : ∀ p∈basis (factors fs), p.1≤p.2 := by
  intro p t
  obtain ⟨q,h,rfl⟩ := List.mem_map.mp (List.mem_eraseDups.mp t)
  obtain ⟨f,_,m⟩ := List.mem_flatMap.mp h
  simp only [atoms,List.mem_cons,List.not_mem_nil,or_false] at m
  rcases m with rfl|rfl|rfl <;> simp [key] <;> omega

#print axioms expansion
end Parity
end CutModel
