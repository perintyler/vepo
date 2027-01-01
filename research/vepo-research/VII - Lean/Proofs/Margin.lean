import Std
namespace Waves

/-- C=2h, largest=2h+x, m is the rest of the prefix, y its final
    block and z the next block. u,v are the prefix after exclusion of the
    largest, clipped at 2h and h respectively. t is the remaining tail. -/
theorem margin {h x m y z u v t s : Nat}
    (hn : 1 ≤ h) (lo : 1 ≤ x)
    (ym : y ≤ m) (ys : y ≤ 2*h) (zy : z ≤ y) (zh : z ≤ h)
    (ts : t < h) (tz : t = 0 ∨ 2*t+2 ≤ 2*z+h)
    (big : u = m ∨ 2*h+y < m) (small : v = m ∨ h ≤ v)
    (one : 2*h+x+m ≤ s)
    (two : 2*h+u+z ≤ s)
    (three : min (2*h+x) (3*h) + v + min z (h-1) ≤ s)
    (four : 2*h+x+(m-y) + min y (2*h-1) + min z 1 ≤ s) :
    5*(2*h+x+m+z+t+1) ≤ 7*s := by
  by_cases full : y = 2*h
  · rcases big with e|e <;> omega
  rcases big with rfl|e
  · by_cases pos : z = 0
    · omega
    by_cases large : h ≤ x
    · omega
    rcases small with eq|le
    · by_cases top : z = h <;> omega
    · omega
  · omega

def geom : List Nat → Prop
  | [] => True
  | a::as => a ≤ 2^as.length ∧ geom as

theorem tailBound (xs : List Nat) (g : geom xs) : xs.sum < 2^xs.length := by
  induction xs with
  | nil => decide
  | cons a xs ih =>
    obtain ⟨ha,h⟩ := g
    have := ih h
    rw [List.length_cons,List.sum_cons,Nat.pow_succ]
    omega

def sorted (l : List Nat) := l.Pairwise (· ≥ ·)

theorem tailRefine {z : Nat} {xs : List Nat}
    (g : geom xs) (s : sorted (z::xs)) :
    xs.sum = 0 ∨ 2*xs.sum+2 ≤ 2*z+2^xs.length := by
  cases xs with
  | nil => exact Or.inl rfl
  | cons a as =>
    have t := tailBound as g.2
    have le : z ≥ a := (List.pairwise_cons.mp s).1 a (by simp)
    rw [List.length_cons,List.sum_cons,Nat.pow_succ]
    omega

def clip (h : Nat) (xs : List Nat) := (xs.map (min h)).sum

theorem clipBound (h : Nat) (xs : List Nat) :
    clip h xs = xs.sum ∨ (h < xs.sum ∧ h ≤ clip h xs) := by
  induction xs with
  | nil => exact Or.inl rfl
  | cons a xs ih =>
    have eq : clip h (a::xs) = min h a + clip h xs := by simp [clip]
    rw [eq,List.sum_cons]
    omega

theorem split {a y : Nat} {xs : List Nat} (g : geom (y::xs))
    (gt : 2 < a) (le : a ≤ 2^(xs.length+1)) :
    ∃ mid last z rest, y::xs = mid ++ last::z::rest ∧
      2*2^rest.length < a ∧ a ≤ 4*2^rest.length ∧
      last ≤ 2*2^rest.length ∧ geom (z::rest) := by
  induction xs generalizing y with
  | nil => simp at le; omega
  | cons z rest ih =>
    obtain ⟨b,t⟩ := g
    by_cases hi : 2*2^rest.length < a
    · rw [List.length_cons,Nat.pow_succ,Nat.pow_succ] at le
      rw [List.length_cons,Nat.pow_succ] at b
      exact ⟨[],y,z,rest,rfl,hi,by omega,by omega,t⟩
    · obtain ⟨m,l,k,r,e,h⟩ := ih t (by rw [Nat.pow_succ]; omega)
      exact ⟨y::m,l,k,r,by simp [e],h⟩

#print axioms margin
#print axioms split
end Waves
