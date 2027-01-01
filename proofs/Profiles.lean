import Grid
namespace Grid
open Envelope
structure Pt where
  u : Nat
  v : Nat
  name : Nat
  deriving DecidableEq, Repr

def cost (p q : Nat) (a : Pt) := a.u*p + a.v*q
def beats (p q : Nat) (a b : Pt) := Before (cost p q a) a.name (cost p q b) b.name
def inside (D : Nat) (a : Pt) := a.u ≤ D ∧ a.v ≤ D
def box (D : Nat) (L : List Pt) := ∀ a ∈ L, inside D a
def Pos (x y : Nat) := 0 < x ∧ 0 < y
def Small (N x y : Nat) := Pos x y ∧ x ≤ N ∧ y ≤ N

variable {u v a b x y p q D : Nat}

theorem orient (ux : u < a) (vb : b ≤ v) (ha : a ≤ D)
    (side : Side v (D-u) p q x y) :
    (u*p+v*q ≤ a*p+b*q → u*x+v*y ≤ a*x+b*y) ∧
    (u*p+v*q < a*p+b*q → u*x+v*y < a*x+b*y) := by
  obtain ⟨l,r⟩ := side (v-b) (a-u) (by omega) (by omega) (by omega)
  have sub (i j k : Nat) (h : j ≤ i) : (i-j)*k + j*k = i*k := by
    rw [← Nat.add_mul,Nat.sub_add_cancel h]
  have h₁ := sub v b q vb
  have h₂ := sub a u p (by omega)
  have h₃ := sub v b y vb
  have h₄ := sub a u x (by omega)
  omega

theorem preserve (hp : Pos p q) (hx : Pos x y) (ha : a ≤ D) (hb : b ≤ D)
    (l : Side v (D-u) p q x y) (r : Side u (D-v) q p y x) :
    (u*p+v*q ≤ a*p+b*q → u*x+v*y ≤ a*x+b*y) ∧
    (u*p+v*q < a*p+b*q → u*x+v*y < a*x+b*y) := by
  by_cases h : u < a
  · by_cases t : b ≤ v
    · exact orient h t ha l
    have := Nat.mul_lt_mul_of_pos_right h hx.1
    have := Nat.mul_lt_mul_of_pos_right (Nat.lt_of_not_ge t) hx.2
    omega
  by_cases t : v < b
  · have := orient t (Nat.le_of_not_gt h) hb r
    omega
  have i := Nat.mul_le_mul_right p (Nat.le_of_not_gt h)
  have j := Nat.mul_le_mul_right q (Nat.le_of_not_gt t)
  by_cases e : u = a
  · by_cases f : v = b
    · subst u; subst v; omega
    have := Nat.mul_lt_mul_of_pos_right (show b < v by omega) hp.2
    omega
  have := Nat.mul_lt_mul_of_pos_right (show a < u by omega) hp.1
  omega

/-- One representative preserves every weak or strict victory of the
    designated profile, including comparisons to profiles in a different list. -/
theorem witness {z : Pt} (bound : inside D z) (pos : Pos p q) :
    ∃ x y, Small (D+1) x y ∧ ∀ t, inside D t →
      (beats p q z t → beats x y z t) ∧ (beats x y t z → beats p q t z) := by
  obtain ⟨x,y,i,j,k,m,l,r⟩ := sample bound.1 bound.2 pos.1 pos.2
  refine ⟨x,y,⟨⟨i,k⟩,j,m⟩,fun t ht => ?_⟩
  have := preserve pos ⟨i,k⟩ ht.1 ht.2 l r
  unfold beats Before cost
  omega

def BestAt (L : List Pt) (p q : Nat) (z : Pt) :=
  z ∈ L ∧ ∀ t ∈ L, beats p q z t

def answer (L : List Pt) (p q id score : Nat) :=
  ∃ z, BestAt L p q z ∧ z.name=id ∧ cost p q z=score

def Same (L M : List Pt) (p q : Nat) :=
  ∀ i n, answer L p q i n ↔ answer M p q i n

variable {L M : List Pt} {z : Pt}

theorem support (l : box D L) (pos : Pos p q) (win : BestAt L p q z) :
    ∃ x y, Small (D+1) x y ∧ BestAt L x y z := by
  obtain ⟨x,y,b,h⟩ := witness (l _ win.1) pos
  exact ⟨x,y,b,win.1,fun t m => (h t (l t m)).1 (win.2 _ m)⟩

def covers (L M : List Pt) (p q : Nat) :=
  ∀ t ∈ M, ∃ z ∈ L, beats p q z t

theorem everywhere (l : box D L) (m : box D M)
    (check : ∀ x y, Small (D+1) x y → covers L M x y) (pos : Pos p q) :
    covers L M p q := by
  intro t mt
  obtain ⟨x,y,b,h⟩ := witness (m _ mt) pos
  obtain ⟨z,mz,le⟩ := check x y b t mt
  exact ⟨z,mz,(h z (l _ mz)).2 le⟩

theorem move (f : covers M L p q) (g : covers L M p q) {i n} :
    answer L p q i n → answer M p q i n := by
  rintro ⟨z,⟨mz,lo⟩,rfl,rfl⟩
  have low : ∀ t ∈ M, beats p q z t := by
    intro t mt
    obtain ⟨j,mj,h⟩ := g t mt
    have := lo j mj
    unfold beats Before at *
    omega
  obtain ⟨k,mk,h⟩ := f z mz
  have l := low k mk
  unfold beats Before at *
  refine ⟨k,⟨mk,fun t mt => ?_⟩,by omega,by omega⟩
  have := low t mt
  unfold beats Before
  omega

theorem attainAt (mz : z ∈ L) : ∃ t, BestAt L p q t := by
  obtain ⟨s,⟨a,ma,ea⟩,min⟩ := least
    (p:=fun n => ∃ t ∈ L, cost p q t=n) ⟨_,z,mz,rfl⟩
  obtain ⟨i,⟨t,mt,et,ei⟩,lex⟩ := least
    (p:=fun i => ∃ t ∈ L, cost p q t=s ∧ t.name=i) ⟨_,a,ma,ea,rfl⟩
  refine ⟨t,mt,fun j mj => ?_⟩
  have le := min _ ⟨j,mj,rfl⟩
  unfold beats Before
  by_cases eq : cost p q j = s
  · have := lex _ ⟨j,mj,eq,rfl⟩
    omega
  · omega

theorem ofSame (h : Same L M p q) : covers L M p q := by
  intro z mz
  obtain ⟨a,t⟩ := attainAt (p:=p) (q:=q) mz
  obtain ⟨b,bb,ei,en⟩ := (h _ _).mpr ⟨a,t,rfl,rfl⟩
  have le := t.2 z mz
  exact ⟨b,bb.1,by unfold beats Before at *; omega⟩

theorem finiteGrid (l : box D L) (m : box D M) :
    (∀ x y, Small (D+1) x y → Same L M x y) ↔
    ∀ p q, Pos p q → Same L M p q := by
  refine ⟨fun h x y pos i n => ?_,fun h x y b => h x y b.1⟩
  have f := everywhere l m (fun u v b => ofSame (h u v b)) pos
  have g := everywhere m l (fun u v b => ofSame (fun a k => (h u v b a k).symm)) pos
  exact ⟨move g f,move f g⟩

#print axioms witness
#print axioms support
#print axioms finiteGrid
end Grid
