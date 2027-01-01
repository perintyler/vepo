import EndCases
namespace EndTrim
open scoped Classical
variable {X : Type} {R : X → Nat → Nat → Prop} {x : X} {i j a b : Nat}

variable {d h k n : Nat} {ms ns : List Bool} {w u v : Word}

def mirror : Word → Word
  | [] => []
  | x::xs => x::xs.reverse

theorem involution (w : Word) : mirror (mirror w)=w := by
  cases w <;> simp [mirror]

theorem starts (h : Emits ms d w) : w=[] ∨ ∃ t, w=false::t := by
  cases h <;> simp

theorem mirrorPair (h : Emits ms d w) (b : Bool) :
    mirror (false::b::w)=mirror w ++ [false,b] := by
  rcases starts h with rfl|⟨t,rfl⟩ <;> simp [mirror]

theorem mirrorOne (h : Emits ms d w) :
    mirror (false::w)=mirror w ++ [false] := by
  rcases starts h with rfl|⟨t,rfl⟩ <;> simp [mirror]

theorem turn (h : Emits ms d w) : Emits ms.reverse d (mirror w) := by
  induction h with
  | nil => exact .nil
  | short h ih =>
    rw [List.reverse_cons,mirrorOne h]
    exact join ih (.short .nil)
  | long h ih =>
    rw [List.reverse_cons,mirrorPair h]
    exact join ih (.long .nil)
  | pair b h ih =>
    rw [List.reverse_cons,mirrorPair h]
    exact join ih (.pair b .nil)

theorem mirrorBound (ms : List Bool) (d : Nat) :
    (texts ms d).length≤(texts ms.reverse d).length := by
  have s : (texts ms d).map mirror⊆texts ms.reverse d := by
    intro w m
    obtain ⟨x,p,rfl⟩ := List.mem_map.mp m
    exact textLaw.mpr (turn (textLaw.mp p))
  have n : ((texts ms d).map mirror).Nodup :=
    List.Pairwise.map _ (fun i j u h => u (by simpa [involution] using congrArg mirror h)) (unique ..)
  simpa using n.length_le_of_subset s

theorem mirrorCount (ms : List Bool) (a b d : Nat) :
    amount ms a b d=amount ms.reverse b a d := by
  have z (ws : List Bool) : (texts ws d).length=(texts ws.reverse d).length :=
    Nat.le_antisymm (mirrorBound ..) (by simpa using mirrorBound ws.reverse d)
  unfold amount outputs
  rw [z]
  simp [pad]

theorem threeCounts (e : ms.reverse=ms) (a d : Nat) :
    signed ms a a d=2*amount ms a (a+1) d-amount ms (a+1) (a+1) d-amount ms a a d := by
  have u := mirrorCount ms (a+1) a d
  rw [e] at u
  unfold signed
  omega

#print axioms threeCounts
end EndTrim
