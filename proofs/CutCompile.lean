import CutTables
namespace CutModel

def delta (t : Table) := t true true + t false false - t true false - t false true

def merge (g h : Net) : Net := ⟨g.offset+h.offset,g.arcs++h.arcs⟩

def unary (i : Nat) (u v : Int) : Net :=
  if u≤v then ⟨u,[⟨.var i,.fixed false,(v-u).toNat⟩]⟩
  else ⟨v,[⟨.fixed true,.var i,(u-v).toNat⟩]⟩

def pairNet (p : Pair) (t : Table) : Net :=
  if p.1=p.2 then unary p.1 (t false false) (t true true)
  else merge (unary p.1 (t false false) (t true false + delta t))
    (merge (unary p.2 0 (t false true-t false false))
      ⟨0,[⟨.var p.1,.var p.2,(-delta t).toNat⟩]⟩)

theorem combine (x h : Bits) (g r : Net) :
    value (merge g r) x h=value g x h+value r x h := by
  have s (es : List Arc) : cost x h (es++r.arcs)=cost x h es+cost x h r.arcs := by
    induction es <;> simp_all [cost,Int.add_assoc]
  simp only [value,merge,s]
  omega

theorem single (x h : Bits) (i : Nat) (u v : Int) :
    value (unary i u v) x h = if x i then v else u := by
  unfold unary
  split <;> cases e : x i <;> simp [value,cost,fee,side,e] <;> omega

theorem pair (x h : Bits) (p : Pair) (t : Table) (a : p.1≠p.2 → delta t≤0) :
    value (pairNet p t) x h=t (x p.1) (x p.2) := by
  unfold pairNet
  split
  · rename_i e
    rw [single,e]
    cases x p.2 <;> rfl
  rename_i e
  specialize a e
  rw [combine,combine,single,single]
  unfold delta at *
  cases u : x p.1 <;> cases v : x p.2 <;> simp [value,cost,fee,side,u,v] <;> omega

def assemble (F : Pair → Table) : List Pair → Net
  | [] => ⟨0,[]⟩
  | p::ps => merge (pairNet p (F p)) (assemble F ps)

def Regular (ks : List Pair) (F : Pair → Table) :=
  ∀ p∈ks, p.1≠p.2 → delta (F p) ≤ 0

theorem compileLaw {ks : List Pair} {F : Pair → Table} (a : Regular ks F) (x h : Bits) :
    value (assemble F ks) x h=evalPairs ks F x := by
  induction ks with
  | nil => simp [assemble,value,cost,evalPairs]
  | cons p ps ih =>
    rw [assemble,combine,pair _ _ _ _ (a p (by simp)),ih (fun q m => a q (by simp [m])),evalPairs]

#print axioms compileLaw
end CutModel
