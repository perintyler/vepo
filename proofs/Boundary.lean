import Diagonal
namespace Groups

def Earlier (n : Nat) := ∀ t i g, t<n → g≤u t i → Pack t (i+1) g 0

theorem Earlier.lower {m n} (p : Earlier n) (a : m≤n) : Earlier m :=
  fun t i g b c => p t i g (by omega) c

theorem reduceLarge {t k g h j} (p : Pack t k g j) (a : h≤j) (b : j≤g) : Pack t k g h := by
  apply shrink p
  unfold block
  suffices ∀ n, Small (List.replicate n (k+1) ++ List.replicate (g-h) k)
      (List.replicate n (k+1) ++ (List.replicate (j-h) (k+1) ++ List.replicate (g-j) k)) by
    have z := this h
    rw [← List.append_assoc,← repeatAdd,show h+(j-h)=j by omega] at z
    exact z
  intro n
  induction n with
  | succ n ih => rw [List.replicate_succ,List.cons_append,List.cons_append]; exact .keep (by omega) ih
  | zero =>
    simp only [List.replicate_zero,List.nil_append]
    rw [show g-h=(j-h)+(g-j) by omega,repeatAdd]
    generalize j-h=m
    induction m with
    | zero => simp only [List.replicate_zero,List.nil_append]; exact fits (by simp) (by simp [List.mem_replicate])
    | succ m ih =>
      rw [List.replicate_succ,List.replicate_succ,List.cons_append,List.cons_append]
      exact .keep (by omega) ih

/-- The simple same-side rule would require two sevens at depth six. -/
theorem detour (p : Earlier 9) : Pack 7 6 9 2 ∧ ¬ Pack 6 7 2 0 := by
  have l := p 6 6 1 (by decide) (by decide)
  have r : Pack 6 5 8 1 :=
    step (y:=1) (x:=7) (e:=0) (by decide) (by decide) (by decide)
      (pad (p 5 5 1 (by decide) (by decide)) (by decide) (by decide) (by decide) (by decide))
      (p 5 3 7 (by decide) (by decide)) (by decide)
  have c : Cut (block 6 9 2) (block 7 1 0 ++ List.replicate 8 1) (block 5 8 1) :=
    .left (.peel (peelAll 7 5))
  exact ⟨.ask c (fill l (by decide)) r, fun h => (by decide : ¬2≤u 6 6) (uniform h)⟩

theorem at4x3 (p : Earlier 4) : Pack 4 3 5 1 := by
  have q4 : Pack 4 3 5 1 :=
    step (y:=1) (x:=4) (e:=0) (by decide) (by decide) (by decide)
      (pad (p 3 3 1 (by decide) (by decide)) (by decide) (by decide) (by decide) (by decide))
      (p 3 1 4 (by decide) (by decide)) (by decide)
  exact q4

theorem at5x3 (p : Earlier 5) : Pack 5 3 10 2 := by
  have q5 : Pack 5 3 10 2 :=
    step (y:=2) (x:=8) (e:=0) (by decide) (by decide) (by decide)
      (pad (p 4 3 2 (by decide) (by decide)) (by decide) (by decide) (by decide) (by decide))
      (p 4 1 8 (by decide) (by decide)) (by decide)
  exact q5

theorem at6x3 (p : Earlier 6) : Pack 6 3 21 1 := by
  have q6 : Pack 6 3 21 1 :=
    step (y:=5) (x:=16) (e:=0) (by decide) (by decide) (by decide)
      (pad (p 5 3 5 (by decide) (by decide)) (by decide) (by decide) (by decide) (by decide))
      (p 5 1 16 (by decide) (by decide)) (by decide)
  exact q6

theorem at8x5 (p : Earlier 8) : Pack 8 5 51 1 := by
  have q7 : Pack 7 5 19 1 :=
    step (y:=3) (x:=16) (e:=0) (by decide) (by decide) (by decide)
      (pad (p 6 5 3 (by decide) (by decide)) (by decide) (by decide) (by decide) (by decide))
      (p 6 3 16 (by decide) (by decide)) (by decide)
  have q8 : Pack 8 5 51 1 :=
    step (y:=19) (x:=32) (e:=0) (by decide) (by decide) (by decide)
      q7
      (p 7 3 32 (by decide) (by decide)) (by decide)
  exact q8

theorem at9x5 (p : Earlier 9) : Pack 9 5 102 2 := by
  have q9 : Pack 9 5 102 2 :=
    step (y:=38) (x:=64) (e:=0) (by decide) (by decide) (by decide)
      (pad (p 8 5 38 (by decide) (by decide)) (by decide) (by decide) (by decide) (by decide))
      (p 8 3 64 (by decide) (by decide)) (by decide)
  exact q9

theorem at9x6 (p : Earlier 9) : Pack 9 6 85 2 := by
  have q8 : Pack 8 6 34 2 :=
    step (y:=9) (x:=25) (e:=0) (by decide) (by decide) (by decide)
      (detour p).1
      (p 7 4 25 (by decide) (by decide)) (by decide)
  have q9 : Pack 9 6 85 2 :=
    step (y:=34) (x:=51) (e:=1) (by decide) (by decide) (by decide)
      q8
      (reduceLarge (at8x5 (p.lower (by decide))) (by decide) (by decide)) (by decide)
  exact q9

theorem at10x5 (p : Earlier 10) : Pack 10 5 204 4 := by
  have q10 : Pack 10 5 204 4 :=
    step (y:=76) (x:=128) (e:=0) (by decide) (by decide) (by decide)
      (pad (p 9 5 76 (by decide) (by decide)) (by decide) (by decide) (by decide) (by decide))
      (p 9 3 128 (by decide) (by decide)) (by decide)
  exact q10

theorem at10x6 (p : Earlier 10) : Pack 10 6 170 4 := by
  have q9 : Pack 9 6 68 4 :=
    step (y:=17) (x:=51) (e:=0) (by decide) (by decide) (by decide)
      (pad (p 8 6 17 (by decide) (by decide)) (by decide) (by decide) (by decide) (by decide))
      (p 8 4 51 (by decide) (by decide)) (by decide)
  have q10 : Pack 10 6 170 4 :=
    step (y:=68) (x:=102) (e:=2) (by decide) (by decide) (by decide)
      q9
      (reduceLarge (at9x5 (p.lower (by decide))) (by decide) (by decide)) (by decide)
  exact q10

theorem at11x6 (p : Earlier 11) : Pack 11 6 341 2 := by
  have q11 : Pack 11 6 341 2 :=
    step (y:=137) (x:=204) (e:=4) (by decide) (by decide) (by decide)
      (pad (p 10 6 137 (by decide) (by decide)) (by decide) (by decide) (by decide) (by decide))
      (reduceLarge (at10x5 (p.lower (by decide))) (by decide) (by decide)) (by decide)
  exact q11

theorem at11x7 (p : Earlier 11) : Pack 11 7 292 4 := by
  have q9 : Pack 9 7 37 4 :=
    step (y:=4) (x:=33) (e:=0) (by decide) (by decide) (by decide)
      (pad (p 8 7 4 (by decide) (by decide)) (by decide) (by decide) (by decide) (by decide))
      (p 8 5 33 (by decide) (by decide)) (by decide)
  have q10 : Pack 10 7 122 4 :=
    step (y:=37) (x:=85) (e:=0) (by decide) (by decide) (by decide)
      q9
      (p 9 5 85 (by decide) (by decide)) (by decide)
  have q11 : Pack 11 7 292 4 :=
    step (y:=122) (x:=170) (e:=4) (by decide) (by decide) (by decide)
      q10
      (reduceLarge (at10x6 (p.lower (by decide))) (by decide) (by decide)) (by decide)
  exact q11

theorem at12x7 (p : Earlier 12) : Pack 12 7 585 1 := by
  have q11 : Pack 11 7 244 1 :=
    step (y:=74) (x:=170) (e:=0) (by decide) (by decide) (by decide)
      (pad (p 10 7 74 (by decide) (by decide)) (by decide) (by decide) (by decide) (by decide))
      (p 10 5 170 (by decide) (by decide)) (by decide)
  have q12 : Pack 12 7 585 1 :=
    step (y:=244) (x:=341) (e:=2) (by decide) (by decide) (by decide)
      q11
      (reduceLarge (at11x6 (p.lower (by decide))) (by decide) (by decide)) (by decide)
  exact q12

def special : List (Nat × Nat) :=
  [(4,3),(5,3),(6,3),(8,5),(9,5),(9,6),(10,5),(10,6),(11,6),(11,7),(12,7)]

def trigger (t i : Nat) := 2^t < (i+2)*u t (i+1)+u t i

def boundaryTest (t i : Nat) : Bool := decide
  (2^t < (i+2)*u t (i+1)+u t i → (i+1)*u t i < 2^t →
    u (t-1) i + u (t-1) (i-1) < u t i+(i+1)*(i+1) → (t,i+1) ∈ special)

theorem boundaryCheck : scan (fun t => scan (boundaryTest t) (t+1)) 13=true := by decide +kernel

theorem initial {t i h} (p : Earlier t) (low : t≤12) (d : trigger t i)
    (bad : u (t-1) i + u (t-1) (i-1) < u t i+(i+1)*(i+1))
    (pos : 0<h) (m : (i+1)*u t i+h ≤ 2^t) : Pack t (i+1) (u t i) h := by
  have r : i ≤ t := by
    by_cases e : t < i
    · unfold trigger at d
      rw [beyond e, beyond (by omega : t<i+1)] at d
      simp at d
    omega
  have z := checked (checked boundaryCheck (show t<13 by omega)) (Nat.lt_succ_of_le r)
  unfold boundaryTest at z
  have x := of_decide_eq_true z d (by omega) bad
  simp only [special,List.mem_cons,List.not_mem_nil,or_false,Prod.mk.injEq,Nat.succ.injEq] at x
  rcases x with ⟨rfl,a⟩|⟨rfl,a⟩|⟨rfl,a⟩|⟨rfl,a⟩|⟨rfl,a⟩|⟨rfl,a⟩|⟨rfl,a⟩|⟨rfl,a⟩|⟨rfl,a⟩|⟨rfl,a⟩|⟨rfl,a⟩
  · have b : i=2 := by omega
    subst i
    change 15+h≤16 at m
    exact reduceLarge (at4x3 p) (by omega) (by decide)
  · have b : i=2 := by omega
    subst i
    change 30+h≤32 at m
    exact reduceLarge (at5x3 p) (by omega) (by decide)
  · have b : i=2 := by omega
    subst i
    change 63+h≤64 at m
    exact reduceLarge (at6x3 p) (by omega) (by decide)
  · have b : i=4 := by omega
    subst i
    change 255+h≤256 at m
    exact reduceLarge (at8x5 p) (by omega) (by decide)
  · have b : i=4 := by omega
    subst i
    change 510+h≤512 at m
    exact reduceLarge (at9x5 p) (by omega) (by decide)
  · have b : i=5 := by omega
    subst i
    change 510+h≤512 at m
    exact reduceLarge (at9x6 p) (by omega) (by decide)
  · have b : i=4 := by omega
    subst i
    change 1020+h≤1024 at m
    exact reduceLarge (at10x5 p) (by omega) (by decide)
  · have b : i=5 := by omega
    subst i
    change 1020+h≤1024 at m
    exact reduceLarge (at10x6 p) (by omega) (by decide)
  · have b : i=5 := by omega
    subst i
    change 2046+h≤2048 at m
    exact reduceLarge (at11x6 p) (by omega) (by decide)
  · have b : i=6 := by omega
    subst i
    change 2044+h≤2048 at m
    exact reduceLarge (at11x7 p) (by omega) (by decide)
  · have b : i=6 := by omega
    subst i
    change 4095+h≤4096 at m
    exact reduceLarge (at12x7 p) (by omega) (by decide)

#print axioms initial
#print axioms detour
end Groups
