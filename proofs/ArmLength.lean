import Observer
namespace Envelope
namespace Arms

def tips (x : Nat) := x < 2
def arms (d : Nat) : Row := fun x c n =>
  tips x ∧ ((c=x ∧ n=0) ∨ (c=2 ∧ n=d))

def Size (E : Extension) (M : Nat) :=
  ∃ xs : Word, xs.length ≤ M ∧ ∀ x, E.fresh x → x ∈ xs

variable {d e i j n m c x : Nat} {E : Extension}

theorem unit (a : 0 < d) : UnitRows tips (arms d) := by
  refine ⟨fun y h => ⟨h,.inl ⟨rfl,rfl⟩⟩,?_⟩
  rintro y z ⟨_,t⟩
  rcases t with t|t <;> omega

theorem outside (s : Separate tips (arms d) E) : ¬ E.fresh 2 :=
  (s.2 0 2 d ⟨by unfold tips;omega,.inr ⟨rfl,rfl⟩⟩).2

theorem transport (nc : c ≠ 2) (p : Path E (arms d) x c n) :
    Path E (arms e) x c n := by
  induction p with
  | old h => exact .old ⟨h.1,.inl (h.2.resolve_right (fun r => nc r.1))⟩
  | self h => exact .self h
  | step h m _ ih => exact .step h m (ih nc)

theorem price (s : Separate tips (arms d) E) (p : Path E (arms d) x c n) (root : c=2) :
    d ≤ n ∧ (E.fresh x → d < n) := by
  induction p with
  | old h =>
    have t := h.1
    unfold tips at t
    have u := h.2
    exact ⟨by omega,fun f => False.elim (s.1 _ t f)⟩
  | self h => exact False.elim (outside s (root ▸ h))
  | step f a _ ih =>
    have := ih root
    exact ⟨by omega,fun _ => by omega⟩

theorem anyDepth (p : Path E (arms d) x c n) :
    ∃ m, Path E (arms e) x c m := by
  induction p with
  | old h =>
    rcases h with ⟨l,u|⟨rfl,_⟩⟩
    · exact ⟨_,.old ⟨l,.inl u⟩⟩
    · exact ⟨_,.old ⟨l,.inr ⟨rfl,rfl⟩⟩⟩
  | self h => exact ⟨_,.self h⟩
  | step h a _ ih =>
    obtain ⟨_,w⟩ := ih
    exact ⟨_,.step h a w⟩

theorem countPath (l : Legal tips E) (s : Separate tips (arms d) E)
    (nc : c ≠ 2) (p : Path E (arms d) x c n) :
    ∀ xs : Word, (∀ i, E.fresh i → i ∈ xs) →
      n ≤ xs.length ∧ (E.fresh c → n < xs.length) := by
  obtain ⟨_,r,ord⟩ := l
  suffices aux : ∀ xs : Word, (∀ i, E.fresh i → r i ≤ r x → i ∈ xs) →
      n ≤ xs.length ∧ (E.fresh c → n < xs.length) from
    fun xs a => aux xs (fun i f _ => a i f)
  induction p with
  | old h =>
    obtain ⟨rfl,rfl⟩ := h.2.resolve_right (fun u => nc u.1)
    exact fun _ _ => ⟨Nat.zero_le _,fun f => False.elim (s.1 _ h.1 f)⟩
  | self h =>
    exact fun xs q => ⟨Nat.zero_le _,fun _ => List.length_pos_of_mem (q _ h (Nat.le_refl _))⟩
  | @step x y c n f a u ih =>
    intro xs q
    have m := q x f (Nat.le_refl _)
    have b := List.length_pos_of_mem m
    rcases ord x f y a with t|⟨_,lt⟩
    · have old := (fromOld s t).mp u
      obtain ⟨rfl,rfl⟩ := old.2.resolve_right (fun z => nc z.1)
      exact ⟨b,fun g => False.elim (s.1 _ t g)⟩
    have v := ih nc (xs.erase x) (fun i h g =>
      (List.mem_erase_of_ne (show i ≠ x by intro e;subst i;omega)).mpr (q _ h (by omega)))
    rw [List.length_erase_of_mem m] at v
    exact ⟨by omega,fun h => by have := v.2 h;omega⟩

#print axioms countPath
end Arms
end Envelope
