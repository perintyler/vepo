import RecordTerm
namespace CutModel
namespace Records

def first (t : Table) := t true false-t false false
def second (t : Table) := t false true-t false false
def encode (f : File) :=
  term f.i f.i (first f.tab) ++ term f.j f.j (second f.tab) ++ term f.i f.j (delta f.tab)
def bias (t : Table) := shift (first t)+shift (second t)+shift (delta t)-2*t false false

theorem polynomial (f : File) (x : Bits) :
    f.tab (x f.i) (x f.j) = f.tab false false + first f.tab*prod f.i f.i x +
      second f.tab*prod f.j f.j x + delta f.tab*prod f.i f.j x := by
  unfold prod first second delta
  cases x f.i <;> cases x f.j <;> simp <;> omega

theorem encodeLaw (f : File) (x : Bits) :
    total (encode f) x=bias f.tab+2*f.tab (x f.i) (x f.j) := by
  rw [encode,append,append,weighted,weighted,weighted,bias,polynomial]
  omega

def compile (fs : List File) := fs.flatMap encode
def offset (fs : List File) := (fs.map fun f => bias f.tab).sum

theorem universal (fs : List File) (x : Bits) :
    total (compile fs) x=offset fs+2*price fs x := by
  unfold compile offset
  induction fs with
  | nil => simp [total,read,price]
  | cons f fs ih =>
    rw [List.flatMap_cons,append,encodeLaw,ih,List.map_cons,List.sum_cons,price]
    omega

theorem preserve (fs : List File) : Best (total (compile fs))=Best (price fs) := by
  funext x
  apply propext
  simp only [Best,universal]
  exact forall_congr' (fun _ => by omega)

theorem noOdd (ds : List Doc) (x y : Bits) :
    total ds x%2=total ds y%2 := by
  induction ds with
  | nil => rfl
  | cons d ds ih =>
    have h : rate d.t (x d.i) (x d.j)%2=rate d.t (y d.i) (y d.j)%2 := by
      cases d.t <;> cases x d.i <;> cases x d.j <;> cases y d.i <;> cases y d.j <;> decide
    simp only [total,read,List.map_cons,price,project] at ih ⊢
    omega

#print axioms universal
#print axioms preserve
end Records
end CutModel
