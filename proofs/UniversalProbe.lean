import BankAnswer
namespace Envelope
namespace FixedProbe

def Capped (I : Nat → Prop) (H : Row) (D : Nat) :=
  ∀ w, Over I w → 2 ≤ w.length → ∀ c n, Best H w c n → n ≤ D*w.length

def Original (I : Nat → Prop) (B K : Nat) (H G : Row) :=
  ∀ w, Over I w → 2 ≤ w.length → ∀ c,
    Picks (Path (bank I B K) H) w c ↔ Picks (Path (bank I B K) G) w c

variable {H G : Row} {I : Nat → Prop} {w : Word} {B K D c n : Nat}

theorem short (h : Bound I H B) (g : Bound I G B) :
    Responses I B K H G ↔
    ∀ w, Over I w → 2 ≤ w.length → ∀ c n, n < K*w.length → (Best H w c n ↔ Best G w c n) := by
  constructor
  · intro r w o a c n l
    exact ⟨decode h g r o a l,decode g h (reverse r) o a l⟩
  · intro u w o a s l c b
    rw [observed h o a l b,observed g o a l b]
    exact exists_congr (fun m => and_congr_left fun z => u w o a c m (by omega))

theorem smallRows (d : ∀ x c n, H x c n → ∃ m, H x c m ∧ m ≤ D) : Capped I H D := by
  have go (u : Word) {i z : Nat} (a : Sum H u i z) :
      ∃ m, Sum H u i m ∧ m ≤ D*u.length := by
    induction u generalizing z with
    | nil => exact ⟨0,rfl,Nat.zero_le _⟩
    | cons x u ih =>
      obtain ⟨j,l,b,p,_⟩ := a
      obtain ⟨s,h,t⟩ := d x i j b
      obtain ⟨m,r,v⟩ := ih p
      exact ⟨_,⟨s,m,h,r,rfl⟩,by rw [List.length_cons,Nat.mul_succ];omega⟩
  intro u _ _ i z p
  obtain ⟨m,s,l⟩ := go u p.1
  have := p.2 i m s
  unfold Before at this
  omega

theorem sufficient (h : Bound I H B) (g : Bound I G B)
    (a : Capped I H D) (b : Capped I G D) :
    Responses I B (D+1) H G ↔ Pure I H G := by
  rw [short h g]
  constructor
  · intro u w o l c n
    have ok := u w o l c n
    rw [Nat.succ_mul] at ok
    exact ⟨fun p => (ok (by have := a w o l c n p;omega)).mp p,
      fun p => (ok (by have := b w o l c n p;omega)).mpr p⟩
  · exact fun u w o l c n _ => u w o l c n

theorem after (h : Bound I H B) (o : Over I w) :
    Picks (Path (bank I B K) H) w c ↔ Picks H w c := by
  have same (u : Word) (a : Over I u) (d m : Nat) :
      Sum (Path (bank I B K) H) u d m ↔ Sum H u d m := by
    induction u generalizing m with
    | nil => rfl
    | cons x u ih =>
      simp only [Sum,fromOld (apart h) (a x (by simp)),ih (fun i p => a i (by simp [p]))]
  simp only [Picks,Best,same w o]

theorem cappedEnd (h : Bound I H B) (g : Bound I G B) (b : Capped I G D)
    (test : Responses I B D H G) (raw : Original I B D H G)
    (o : Over I w) (l : 2 ≤ w.length) (a : n ≤ D*w.length) (p : Best H w c n) :
    Best G w c n := by
  have q := raw w o l c
  rw [after h o,after g o] at q
  obtain ⟨_,m,t⟩ := q.mp ⟨l,n,p⟩
  have u := b w o l c m t
  have same := (short h g).mp test w o l c
  by_cases below : n < D*w.length
  · exact (same n below).mp p
  by_cases low : m < D*w.length
  · have := (unique p ((same m low).mpr t)).2
    omega
  rwa [show n=m by omega]

theorem sharpBank (h : Bound I H B) (g : Bound I G B)
    (a : Capped I H D) (b : Capped I G D) :
    Responses I B D H G ∧ Original I B D H G ↔ Pure I H G := by
  constructor
  · rintro ⟨r,u⟩ w o l c n
    have v : Original I B D G H := fun z i p t => (u z i p t).symm
    exact ⟨fun p => cappedEnd h g b r u o l (a _ o l _ _ p) p,
      fun p => cappedEnd g h a (reverse r) v o l (b _ o l _ _ p) p⟩
  · intro p
    refine ⟨(short h g).mpr (fun w o l c n _ => p w o l c n),?_⟩
    intro w o l c
    rw [after h o,after g o]
    exact and_congr_right fun _ => exists_congr (p w o l c)

theorem universal (h : Bound I H B) (g : Bound I G B)
    (rh : UnitRows I H) (rg : UnitRows I G) (a : Capped I H D) (b : Capped I G D) :
    Responses I B (D+1) H G ↔ Substitutable I H G :=
  (sufficient h g a b).trans (full h g rh rg).symm

#print axioms short
#print axioms sufficient
#print axioms sharpBank
#print axioms universal
end FixedProbe
end Envelope
