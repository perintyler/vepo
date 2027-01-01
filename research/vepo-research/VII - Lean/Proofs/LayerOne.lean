import LayerQuarter
namespace EndTrim
namespace Layers
open scoped Classical
variable {X I : Type} {xs : List X} {A : X → Prop} {F : I → X → Prop}
variable {i : I} {is js : List I} {n d k q g : Nat} {ms : Word}

variable {W M B N m a b lo hi : Int}

variable {U V0 Y Z H J C : Int}

variable {D K P h j e : Nat} {edges : List I → Nat}

abbrev width (ms : Word) (q : Nat) := ms.length-q
abbrev markers (ms : Word) := ms.count false

def Model (ms : Word) (q K n : Nat) (edges : List Nat → Nat) :=
  Spectrum (fullList ms q) (ends ms q) (atShift ms q) (shifts q) edges
    (width ms q) (markers ms) K n

structure Budget (ms : Word) (q g K n : Nat) : Prop where
  pos : 2≤q
  guards : Guards ms q g
  space : Space (width ms q) (markers ms) K n
  bits : digits q*(n+1)+2≤K
  phase : (n+3)*markers ms+digits (2*q)+2≤g+K*pairs n

def recoverLayer (ms : Word) (q K n : Nat) (U : Int) :=
  let P := width ms q
  let D := markers ms
  let B := quarter P D K n
  select n (power (scale P D K n)) (power K) B B U

theorem signedAnswer {edges : List Nat → Nat} (b : Budget ms q g K n)
    (m : Model ms q K n edges) :
    recoverLayer ms q K n (signed ms (2*q-1) (2*q-1) (2*q))=answer (shifts q) edges n := by
  have k := b.bits
  have h := b.guards
  have y : g≤width ms q := by
    obtain ⟨ys,x⟩ := h.initial
    unfold width
    rw [x,List.length_append,List.length_replicate]
    omega
  have t := transfer h (Nat.lt_of_lt_of_le (by decide : 0<2) b.pos)
  exact price b.space m (headroom b.space (by omega))
    ⟨t.1,Int.le_trans t.2 (correction y b.phase)⟩
    (bill b.space k (Nat.le_succ _)) (bill b.space k (Nat.le_refl _)) (roomLeft k)

def recoverOne (ms : Word) (q K n N : Nat) :=
  recoverLayer ms q K n (Tags.recoverCount ms (2*q) N)

theorem oneAnswer {edges : List Nat → Nat} (b : Budget ms q g K n)
    (m : Model ms q K n edges) :
    recoverOne ms q K n (texts (Tags.instanceWord ms (2*q)) (2*q)).length=
      answer (shifts q) edges n := by
  have := b.pos
  rw [recoverOne,Tags.oneCall ms (by omega)]
  exact signedAnswer b m

#print axioms oneAnswer
end Layers
end EndTrim
