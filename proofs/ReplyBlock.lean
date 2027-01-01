import ReplyFixed
namespace Envelope
namespace ReplyCost
variable {Q : Type} {r a b : Q → Bool} {q : Q} {qs : List Q} {x y : Bool} {f g h e n k m p : Nat}

theorem relax {t : Tree Q} (u : safe r x t f e n) (l : g≤f) (d : h≤e) (b : n≤m) :
    safe r x t g h m := by
  induction t generalizing f e n g h m with
  | stop => exact u
  | ask _ _ ih =>
    rw [safe] at u ⊢
    exact ⟨by omega,ih _ u.2.1 l d (by omega),
      fun p => ih _ (u.2.2.1 (by omega)) (by omega) d (by omega),
      fun p => ih _ (u.2.2.2 (by omega)) l (by omega) (by omega)⟩

def block (q : Q) (t : Bool → Tree Q) : Nat → Nat → Tree Q
  | 0,k => t (decide (k=0))
  | n+1,k => .ask q fun y => block q t n (if y=some true then k-1 else k)

theorem blockList {t : Bool → Tree Q} (a : ∀ x, Fixed (t x) qs) :
    Fixed (block q t n k) (List.replicate n q ++ qs) := by
  induction n generalizing k with
  | zero => simpa [block] using a (decide (k=0))
  | succ n ih =>
    rw [block,List.replicate_succ,List.cons_append]
    exact .ask fun _ => ih

theorem blockLaw {t : Bool → Tree Q} (a : safe r x (t (r q)) f e m)
    (u : r q=true → k=0 ∨ k+f+e≤n) (v : r q=false → f<k) :
    safe r x (block q t n k) f e (n+m) := by
  induction n generalizing f e k with
  | zero =>
    have p : decide (k=0)=r q := by
      cases h : r q
      · have := v h
        simp;omega
      have := u h
      simp;omega
    rw [block,p,Nat.zero_add]
    exact a
  | succ n ih =>
    rw [block,safe,show n+1+m-1=n+m by omega]
    refine ⟨by omega,ih a ?_ ?_,?_,?_⟩
    · intro l
      have := u l
      simp [l];omega
    · intro l
      simpa [l] using v l
    · intro h
      apply ih (relax a (by omega) (Nat.le_refl _) (Nat.le_refl _))
      · intro l
        have := u l
        simp [l];omega
      intro l
      have := v l
      simp [l];omega
    intro h
    simp only [reduceCtorEq,ite_false]
    exact ih (relax a (Nat.le_refl _) (by omega) (Nat.le_refl _))
      (fun l => by have := u l;omega) (fun l => v l)

#print axioms blockLaw
end ReplyCost
end Envelope
