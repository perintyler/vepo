import PaddingCertificate
namespace Comparator
namespace Search
namespace Padding
open Transcript
variable {X Y Q R : Type} {k n e : Nat}

variable {p : Oracle X Q} {f : Oracle Y R}

theorem subtract [Nonempty Y] {x : X} (c : costs p x n) (a : can (both p f) k) :
    n≤k ∧ can f (k-n) := by
  obtain ⟨t,h⟩ := a
  have u (y : Y) : n≤k ∧ readout (f y) (prune p x t)=y ∧
      (trace (f y) (prune p x t)).length≤k-n := by
    obtain ⟨l,r⟩ := pruneLaw p f x y t
    have d := c _ (certificate h x y)
    have b := (h (x,y)).2
    rw [(h (x,y)).1] at l
    exact ⟨by omega,l,by omega⟩
  obtain ⟨y⟩ := ‹Nonempty Y›
  exact ⟨(u y).1,_,fun z => (u z).2⟩

def compose (q : Q) (r : R) (t : Tree Q Bool X) (u : Tree R Bool Y) :
    Tree (Q × R) Bool (X × Y) :=
  chain (fun i => (i,r)) t fun x =>
    chain (fun j => (q,j)) u fun y => .stop (x,y)

theorem add {q : Q} {r : R} (a : ∀ x, p x q=true) (b : ∀ y, f y r=true)
    (l : can p n) (s : can f e) : can (both p f) (n+e) := by
  obtain ⟨t,h⟩ := l
  obtain ⟨u,g⟩ := s
  refine ⟨compose q r t u,?_⟩
  rintro ⟨x,y⟩
  have i (v) : both p f (x,y) (v,r)=p x v := by simp [both,b]
  have j (w) : both p f (x,y) (q,w)=f y w := by simp [both,a]
  unfold compose
  rw [(bindLaw _ _ _ _ _ i).1,(bindLaw _ _ _ _ _ j).1,
      (bindLaw _ _ _ _ _ i).2,(bindLaw _ _ _ _ _ j).2]
  simp [readout,trace,(h x).1,(g y).1]
  exact Nat.add_le_add (h x).2 (g y).2

theorem monotone (a : can p n) (h : n≤k) : can p k := by
  obtain ⟨t,p⟩ := a
  exact ⟨t,fun x => ⟨(p x).1,Nat.le_trans (p x).2 h⟩⟩

theorem exactSum [Nonempty Y] {x : X} {q : Q} {r : R}
    (a : ∀ x, p x q=true) (b : ∀ y, f y r=true)
    (c : costs p x n) (l : can p n) :
    can (both p f) k ↔ n≤k ∧ can f (k-n) := by
  refine ⟨subtract c,?_⟩
  rintro ⟨h,s⟩
  exact monotone (add a b l s) (by omega)

#print axioms exactSum
end Padding
end Search
end Comparator
