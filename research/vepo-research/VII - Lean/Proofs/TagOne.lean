import TagWidth
namespace EndTrim
open scoped Classical
variable {X : Type} {R : X → Nat → Nat → Prop} {x : X} {i j a b : Nat}

variable {d h k n : Nat} {ms ns : List Bool} {w u v : Word}

namespace Tags

variable {p q r f s t : Nat} {l m : Word}

theorem extractCount (t : 4≤d) (h : 12*(outputs ms d d d).length < (2:Nat)^n) (s : 3*n≤r) :
    decode (2^n) (count ms d n (2*n+1) r)=signed ms (d-1) (d-1) d := by
  obtain ⟨a,rfl⟩ : ∃ a, d=a+1 := ⟨d-1,by omega⟩
  have y := aggregate t n (r-3*n) ms
  rw [show 3*n+(r-3*n)=r by omega] at y
  apply unpack y
  simpa using (Int.ofNat_lt.mpr h)

def instanceWord (ms : Word) (d : Nat) :=
  query ms d (width ms d) (2*width ms d+1) (3*width ms d)

def recoverCount (ms : Word) (d N : Nat) :=
  decode (2^width ms d) N

theorem oneCall (ms : Word) (t : 4≤d) :
    recoverCount ms d (texts (instanceWord ms d) d).length=signed ms (d-1) (d-1) d :=
  extractCount t (widthBound ms d) (Nat.le_refl _)

theorem sites (ms : Word) (t : 4≤d) :
    (instanceWord ms d).length=7*ms.length+2*d+6*d.log2+31 := by
  simp only [instanceWord,query,left,right,piece,pad,bits,width,
    List.length_append,List.length_replicate]
  omega

theorem sizeBound (ms : Word) (t : 4≤d) :
    (instanceWord ms d).length≤7*(ms.length+2*d)+31 := by
  have := Nat.log2_le_self d
  rw [sites ms t];omega

#print axioms oneCall
#print axioms sizeBound
end Tags
end EndTrim
