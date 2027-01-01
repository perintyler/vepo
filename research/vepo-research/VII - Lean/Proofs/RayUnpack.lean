import RayAbsorb
namespace Envelope
namespace LiteralTest
namespace Rays
open Menus Winners Copies
variable {I : Nat → Prop} {H G : Row} {T U : Table} {i j n m c D : Nat} {ts : List Item}

variable {xs ys : List Token} {t : Token}

def rebuild (D : Nat) (xs : List Token) : List Token → List Token
  | [] => xs
  | .tick i::ys => rebuild D (absorb D i xs) ys
  | _::ys => rebuild D xs ys

def due (D : Nat) (xs ys : List Token) := ∀ t∈ys, ∃ i, t=.tick i ∧ ready D i xs

theorem rebuildLaw (v : plain I xs) (r : due D xs ys) (h : short T D) :
    plain I (rebuild D xs ys) ∧ xs.length=(rebuild D xs ys).length ∧
    (hasOld xs → hasOld (rebuild D xs ys)) ∧
    bill (price T) (rebuild D xs ys) c=bill (price T) (xs++ys) c := by
  induction ys generalizing xs with
  | nil => simp [rebuild,v]
  | cons t ys ih =>
    obtain ⟨i,rfl,p⟩ := r t (by simp)
    obtain ⟨a,b,d,e⟩ := stay (i:=i) (D:=D) v
    have u : due D (absorb D i xs) ys := by
      intro s m
      obtain ⟨j,l,g⟩ := r s (by simp [m])
      exact ⟨j,l,e j g⟩
    obtain ⟨w,z,f,k⟩ := ih a u
    rw [rebuild]
    refine ⟨w,b.trans z,f ∘ d,?_⟩
    rw [k,appendBill,absorbLaw h p,appendBill,bill,assoc,left]

def unpack (D : Nat) (xs : List Token) :=
  rebuild D (xs.filter real) (xs.filter (fun t => !real t))

theorem unpackLaw (h : short T D) (p : admissible I D xs) :
    plain I (unpack D xs) ∧ hasOld (unpack D xs) ∧ 2≤(unpack D xs).length ∧
      bill (price T) (unpack D xs)=bill (price T) xs := by
  have v : plain I (xs.filter real) := by
    intro t m
    obtain ⟨l,b⟩ := List.mem_filter.mp m
    have a := p.1 _ l
    cases t <;> simp [real,basic,allows] at *
    · exact a
    exact ⟨a.1,a.2.1⟩
  have d : due D (xs.filter real) (xs.filter (fun t => !real t)) := by
    intro t m
    obtain ⟨l,b⟩ := List.mem_filter.mp m
    cases t with
    | tick i =>
      obtain ⟨j,k,u,r⟩ := p.2.1 _ l
      exact ⟨i,rfl,j,k,u,List.mem_filter.mpr ⟨r,rfl⟩⟩
    | _ => contradiction
  obtain ⟨a,e,g,_⟩ := rebuildLaw (c:=0) v d h
  obtain ⟨i,k⟩ := p.2.2.1
  refine ⟨a,g ⟨i,List.mem_filter.mpr ⟨k,rfl⟩⟩,Nat.le_trans p.2.2.2 (Nat.le_of_eq e),?_⟩
  exact funext fun c => (rebuildLaw (c:=c) v d h).2.2.2.trans (perm T (List.filter_append_perm _ _))

theorem reduction (h : Valid H I T) (g : Valid G I U) (a : short T D) (b : short U D) :
    Menus.agree I H G ↔ test I D T U := by
  rw [basicLaw h g]
  refine ⟨?_,sufficient a b⟩
  intro r xs p c
  obtain ⟨v,k,l,e⟩ := unpackLaw a p
  rw [← e,← (unpackLaw b p).2.2.2]
  exact r _ v k l c

#print axioms reduction
end Rays
end LiteralTest
end Envelope
