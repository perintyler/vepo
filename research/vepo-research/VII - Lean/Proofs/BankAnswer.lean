import StrictGrid
namespace Envelope
namespace FixedProbe
variable {H G : Row} {I : Nat → Prop} {w : Word} {K B s c n : Nat}

theorem rank (h : Bound I H B) (len : 2 ≤ w.length) (m : Sum H w c n) :
    c < B := by
  cases w with
  | nil => simp at len
  | cons =>
    obtain ⟨_,_,p,_⟩ := m
    exact (h.row _ _ _ p).2

theorem observed (h : Bound I H B) (o : Over I w) (len : 2 ≤ w.length)
    (l : s < K*w.length) (lt : c < B) :
    Picks (Path (bank I B K) H) (ask B K w s) c ↔
      ∃ m, Best H w c m ∧ m ≤ s := by
  have kp : 0 < K := by cases K <;> simp_all
  have pos : 0 < K+1 := by omega
  obtain ⟨lower,upper⟩ := gap kp s
  constructor
  · rintro ⟨_,v,p,minv⟩
    rcases (charges h o l).mp p with a|⟨_,z,t,rfl⟩
    · omega
    obtain ⟨m,u,b⟩ := unscale pos t
    have a := minv _ _ ((charges h o l).mpr (.inl ⟨rfl,rfl⟩))
    unfold Before at a
    have le : m < s+1 := (Nat.mul_lt_mul_left pos).mp (by omega)
    refine ⟨m,⟨u,fun d j r => ?_⟩,by omega⟩
    have win := minv _ _ ((charges h o l).mpr (.inr
      ⟨rank h len r,_,repeatedSum r (K+1),rfl⟩))
    unfold Before at win ⊢
    by_cases g : m < j
    · exact .inl g
    have y := Nat.mul_le_mul_left (K+1) (Nat.le_of_not_lt g)
    have z : m ≤ j := Nat.le_of_mul_le_mul_left (by omega) pos
    omega
  · rintro ⟨m,⟨t,win⟩,le⟩
    have l' : 2 ≤ (ask B K w s).length := by
      rw [arity,Nat.succ_mul]
      omega
    refine ⟨l',_,(charges h o l).mpr (.inr ⟨lt,_,repeatedSum t (K+1),rfl⟩),?_⟩
    intro d j r
    rcases (charges h o l).mp r with ⟨_,rfl⟩|⟨_,z,u,rfl⟩
    · have := Nat.mul_le_mul_left (K+1) le
      exact .inl (by omega)
    obtain ⟨i,a,b⟩ := unscale pos u
    rcases win d i a with g|⟨e,v⟩
    · have := Nat.mul_lt_mul_of_pos_left g pos
      exact .inl (by omega)
    · subst i
      unfold Before
      omega

def Responses (I : Nat → Prop) (B K : Nat) (H G : Row) :=
  ∀ w, Over I w → 2 ≤ w.length → ∀ s, s < K*w.length → ∀ c, c < B →
    (Picks (Path (bank I B K) H) (ask B K w s) c ↔
      Picks (Path (bank I B K) G) (ask B K w s) c)

theorem reverse (r : Responses I B K H G) : Responses I B K G H :=
  fun w o a s l c b => (r w o a s l c b).symm

theorem decode (h : Bound I H B) (g : Bound I G B) (r : Responses I B K H G)
    (o : Over I w) (len : 2 ≤ w.length) (l : n < K*w.length) (p : Best H w c n) :
    Best G w c n := by
  have b := rank h len p.1
  have tr (i : Nat) (a : i < K*w.length) :
      (∃ m, Best H w c m ∧ m ≤ i) ↔ (∃ m, Best G w c m ∧ m ≤ i) := by
    rw [← observed h o len a b,← observed g o len a b]
    exact r _ o len i a c b
  obtain ⟨m,q,u⟩ := (tr n l).mp ⟨n,p,Nat.le_refl _⟩
  obtain ⟨j,t,z⟩ := (tr m (by omega)).mpr ⟨m,q,Nat.le_refl _⟩
  have := (unique p t).2
  rwa [show n=m by omega]

#print axioms observed
#print axioms decode
end FixedProbe
end Envelope
