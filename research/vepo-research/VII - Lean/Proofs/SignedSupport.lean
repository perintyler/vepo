import PriceCell
namespace Envelope
namespace SignedFace
open Copies MaxKey Residual Cells
variable {I : Nat → Prop} {H G : Row} {s u v w r t : Word} {i j : Nat} {n : Int}

def Present (I : Nat → Prop) (H : Row) (s : Word) (j : Nat) :=
  ∀ x ∈ s, Used I H x j

theorem grow (a : Live H I w j) (b : Live H I u j) : Live H I (w++u) j := by
  obtain ⟨t,e,l,n,f⟩ := a
  obtain ⟨v,g,_,m,h⟩ := b
  have p : ((w++t)++(u++v)).Perm ((w++u)++(t++v)) := by
    simpa only [List.append_assoc] using
      ((List.perm_append_comm (l₁:=t) (l₂:=u)).append_right v).append_left w
  exact ⟨t++v,fun x y => (List.mem_append.mp y).elim (e x) (g x),
    (permPick p).mp ⟨by simp; simp at l; omega,n+m,Cells.combine f h⟩⟩

theorem fits (a : Present I H s j) (b : s ≠ []) (h : u ⊆ s) :
    Live H I u j := by
  induction u with
  | nil =>
    obtain ⟨x,m⟩ := List.exists_mem_of_ne_nil s b
    obtain ⟨w,o,_,p⟩ := a x m
    exact ⟨w,o,p⟩
  | cons x u ih =>
    have z := a x (h (by simp))
    exact grow ((Prices.siteLive (Cells.visible z)).mpr z)
      (ih (fun _ y => h (List.mem_cons_of_mem _ y)))

theorem realized (o : Over I w) (a : Picks H w j) (b : s ⊆ w) :
    Present I H s j := fun _ m => ⟨w,o,b m,a⟩

noncomputable def val (H : Row) (u v : Word) (j : Nat) : Int :=
  (cost H u j : Int) - cost H v j

def Face (I : Nat → Prop) (H : Row) (s u v : Word) (j : Nat) (n : Int) :=
  Present I H s j ∧ val H u v j = n ∧ ∀ d, Present I H s d → n ≤ val H u v d

def SameFaces (I : Nat → Prop) (H G : Row) :=
  ∀ s, s ≠ [] → Over I s → ∀ u v, u ⊆ s → v ⊆ s → ∀ j n,
    Face I H s u v j n ↔ Face I G s u v j n

#print axioms fits
end SignedFace
end Envelope
