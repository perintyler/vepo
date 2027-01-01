import CopyVectors
namespace CutModel
namespace Copies
open Records Alignment

def make : Nat → Int → Int → Int → List Word
  | 0,_,_,_ => []
  | n+1,x,y,w =>
    let k : Int := n+1
    let a := x/k
    let b := y/k
    let c := w/k
    pick (1-a) (1-b) c::make n (x-a) (y-b) (w-c)

theorem made (n : Nat) (x y w : Int) (e : fits n x y w) :
    (make n x y w).length=n ∧ (∀ t∈make n x y w, t.length≤8) ∧
      total (make n x y w)=vector x y w := by
  induction n generalizing x y w with
  | zero =>
    simp only [fits,band,Int.natCast_zero] at e
    have a : x=0 := by omega
    have b : y=0 := by omega
    have c : w=0 := by omega
    subst x y w
    exact ⟨rfl,by simp [make],rfl⟩
  | succ n ih =>
    let k : Int := n+1
    obtain ⟨a,b⟩ := peel k x y w (by unfold k;omega) e
    rw [show k-1=n by unfold k;omega] at b
    obtain ⟨h,i⟩ := produce _ _ _ a
    obtain ⟨u,v,z⟩ := ih _ _ _ b
    rw [make]
    refine ⟨?_,?_,?_⟩
    · rw [List.length_cons,u]
    · intro t m
      rcases List.mem_cons.mp m with rfl|f
      · exact h
      exact v _ f
    rw [total,i,z,addition]
    congr 1 <;> omega

def need (x y w : Int) : Nat :=
  let a := max (max x (-x)) (max y (-y))
  let b := max (max (x-w) (w-x)) (max (y-w) (w-y))
  let c := max (max (x-y) (y-x)) (-w)
  (max w (max ((max a b+1)/2) ((c+2)/3))).toNat

theorem minimal (n : Nat) (x y w : Int) : fits n x y w ↔ need x y w≤n := by
  have a (t : Int) : (t+1)/2≤(n : Int) ↔ t≤2*n := by omega
  have b (t : Int) : (t+2)/3≤(n : Int) ↔ t≤3*n := by omega
  simp only [fits,band,need,Int.toNat_le,Int.max_le,a,b]
  omega

theorem exactCopies (n : Nat) (x y w : Int) :
    (∃ ts : List Word, ts.length=n ∧ total ts=vector x y w) ↔ need x y w≤n := by
  rw [← minimal]
  constructor
  · rintro ⟨ts,rfl,a⟩
    obtain ⟨u,v,c,p,q⟩ := necessary ts
    have r := a.symm.trans q
    simp only [vector,Prod.mk.injEq] at r
    obtain ⟨rfl,rfl,rfl⟩ : x=u ∧ y=v ∧ w=c := by omega
    exact p
  intro h
  obtain ⟨u,_,z⟩ := made _ _ _ _ h
  exact ⟨_,u,z⟩

#print axioms made
#print axioms exactCopies
end Copies
end CutModel
