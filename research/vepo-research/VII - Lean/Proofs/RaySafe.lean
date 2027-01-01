import RayClip
namespace Envelope
namespace LiteralTest
namespace Rays
open Menus Winners Copies
variable {I : Nat → Prop} {H G : Row} {T U : Table} {i j n m c D : Nat} {ts : List Item}

variable {xs ys : List Token} {t : Token}

namespace Clip
variable {p q k : Nat}

def clipped (t : Token) := allows V 2 t ∧ real t=true
def run (p : Nat) (xs : List Token) := bill (price (f p)) xs

theorem fixed (p q : Nat) (d : c≠1) (xs : List Token) : run p xs c=run q xs c := by
  have f' (i : Nat) : f p i c=f q i c := by unfold f; split <;> simp_all
  unfold run
  induction xs with
  | nil => rfl
  | cons t xs ih =>
    rw [bill,bill,ih]
    cases t <;> simp [price,quote,leg,close,f']
    rfl

def safe (p : Nat) (t : Token) :=
  (price (f p) t 1).isSome=true ∧
  (∀ m n, price (f p) t 0=some m → price (f p) t 1=some n → m≤n) ∧
  (t≠.old 2 → ∀ n, price (f p) t 1=some n → ∃ k, price (f p) t 2=some k ∧ k<n)

theorem localLaw (u : p=1 ∨ p=2) (v : clipped t) : safe p t := by
  cases t with
  | tick i => simp [clipped,real] at v
  | old i =>
    rcases v.1 with rfl|rfl <;> rcases u with rfl|rfl <;> simp [safe,price,f]
  | pair i j d =>
    obtain ⟨a,b,l⟩ := v.1
    have e : d=0 ∨ d=1 ∨ d=2 := by omega
    rcases a with rfl|rfl <;> rcases b with rfl|rfl <;>
      rcases u with rfl|rfl <;> rcases e with rfl|rfl|rfl <;>
      simp [safe,price,quote,leg,close,cheaper,add,f]

theorem possible (u : p=1 ∨ p=2) (v : ∀ t∈xs, clipped t) :
    ∃ n, run p xs 1=some n ∧
       (∀ m, run p xs 0=some m → m≤n) ∧
       (Token.old 2∉xs → ∃ k, run p xs 2=some k ∧ k+xs.length≤n) := by
  induction xs with
  | nil => simp [run,bill]
  | cons t xs ih =>
    obtain ⟨j,a,b,d⟩ := ih (fun _ m => v _ (by simp [m]))
    obtain ⟨s,l,r⟩ := localLaw u (v t (by simp))
    obtain ⟨k,e⟩ := Option.isSome_iff_exists.mp s
    unfold run at *
    simp only [bill,e,a,add,Option.some.injEq,List.length_cons]
    refine ⟨_,rfl,?_,?_⟩
    · intro m h
      cases g : price (f p) t 0 <;> cases w : bill (price (f p)) xs 0 <;>
        simp [g,w] at h
      have := b _ w
      have := l _ _ g e
      omega
    intro q
    obtain ⟨y,w,f⟩ := d (fun g => q (List.mem_cons_of_mem _ g))
    obtain ⟨x,h,g⟩ := r (fun s => q (by simp [s])) _ e
    rw [h,w]
    exact ⟨_,rfl,by omega⟩

#print axioms possible
end Clip
end Rays
end LiteralTest
end Envelope
