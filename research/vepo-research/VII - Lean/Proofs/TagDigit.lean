import TagAggregate
namespace EndTrim
open scoped Classical
variable {X : Type} {R : X → Nat → Nat → Prop} {x : X} {i j a b : Nat}

variable {d h k n : Nat} {ms ns : List Bool} {w u v : Word}

namespace Tags

variable {p q r f s t : Nat} {l m : Word}

def digit (T N : Int) := (N+T/2)%T-T/2
def tail (T N : Int) := (N-digit T N)/T

def decode (T N : Int) :=
  digit T N + 2*digit T (tail T N) - digit T (tail T (tail T N))

theorem centered {T a : Int} (b : Int) (h : -T<2*a) (y : 2*a<T) :
    digit T (a+T*b)=a ∧ tail T (a+T*b)=b := by
  have e : digit T (a+T*b)=a := by
    rw [digit,show a+T*b+T/2=a+T/2+T*b by omega,Int.add_mul_emod_self_left,
      Int.emod_eq_of_lt (by omega) (by omega)]
    omega
  exact ⟨e,by rw [tail,e,show a+T*b-a=T*b by omega,Int.mul_ediv_cancel_left _ (by omega)]⟩

theorem unpack {T N U n : Int} (h : packed T N U n) (s : 12*n<T) : decode T N=U := by
  obtain ⟨e,b,c,k,rfl,rfl,v⟩ := h
  obtain ⟨h₁,h₂⟩ := centered (T:=T) (a:=e) (b+T*(c+T*k)) (by omega) (by omega)
  obtain ⟨h₃,h₄⟩ := centered (T:=T) (a:=b) (c+T*k) (by omega) (by omega)
  have h₅ := (centered (T:=T) (a:=c) k (by omega) (by omega)).1
  rw [decode,h₁,h₂,h₃,h₄,h₅]

theorem smallBase : packed 12 6 6 1 ∧ decode 12 6≠6 :=
  ⟨⟨6,0,0,0,by decide⟩,by decide⟩

#print axioms unpack
end Tags
end EndTrim
