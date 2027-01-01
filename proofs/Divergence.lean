import Trace
import NarrowWalk
namespace Siblings
variable {V E I A O X : Type}

open Trace

def common : List Bool → List Bool → Nat
  | a::xs,b::ys => if a=b then common xs ys+1 else 0
  | _,_ => 0

theorem bound (xs ys : List Bool) : common xs ys≤xs.length := by
  induction xs generalizing ys with
  | nil => simp [common]
  | cons a xs ih =>
    cases ys with
    | nil => simp [common]
    | cons b ys => simp [common]; split <;> have := ih ys <;> omega

theorem rigid (x y : Input I A) (m : Observer I A Bool O) :
    common (log x m) (log y m)=(log x m).length ↔ log x m=log y m := by
  induction m with
  | done => simp [log,common]
  | ask i f k ih =>
    by_cases e : f (x i)=f (y i)
    · simp [log,common,e,ih]
    · simp [log,common,e]

abbrev Paint (E I A : Type) := E → I → A → Prop
def Obeys (paint : Paint E I A) (e : E) (i : I) (f : A → Bool) (b : Bool) :=
  ∀ v, paint e i v → f v=b

open Classical in
noncomputable def weight (paint : Paint E I A) (x : Input I A) (e : E) :
    Observer I A Bool O → Nat
  | .done _ => 0
  | .ask i f k => if Obeys paint e i f (f (x i)) then
      weight paint x e (k (f (x i)))+1 else 0

def Spells (paint : Paint E I A) (es : List E) (y : Input I A) :=
  ∀ i v, (∃ e∈es, paint e i v) ↔ y i=v

variable {paint : Paint E I A} {es : List E} {x y : Input I A}

theorem sameAnswer (h : Spells paint es y) (i : I) (f : A → Bool) (b : Bool) :
    (∀ e∈es, Obeys paint e i f b) ↔ b=f (y i) := by
  constructor
  · intro t
    obtain ⟨e,m,l⟩ := (h i _).mpr rfl
    exact (t e m _ l).symm
  · rintro rfl e m v l
    rw [← (h i v).mp ⟨e,m,l⟩]

noncomputable def colors (paint : Paint E I A) (x : Input I A) (m : Observer I A Bool O) (e : E) :=
  weight paint x e m

theorem threshold (h : Spells paint es y) (m : Observer I A Bool O)
    (r : Nat) (b : r≤(log x m).length) :
    Safe (colors paint x m) r es ↔ r≤common (log x m) (log y m) := by
  induction m generalizing r with
  | done => simp [log] at b; simp [Safe,b]
  | ask i f k ih =>
    cases r with
    | zero => simp [Safe]
    | succ r =>
      have l : r≤(log x (k (f (x i)))).length := by simpa [log] using b
      have step : Safe (colors paint x (.ask i f k)) (r+1) es ↔
          (∀ e∈es, Obeys paint e i f (f (x i))) ∧ Safe (colors paint x (k (f (x i)))) r es := by
        unfold Safe colors
        simp only [weight]
        constructor
        · intro p
          exact ⟨fun e m => by have := p e m; split at this <;> grind,
            fun e m => by have := p e m; split at this <;> omega⟩
        · rintro ⟨u,v⟩ e m
          simp only [u e m,↓reduceIte]
          exact Nat.succ_le_succ (v e m)
      rw [step,sameAnswer h,ih _ _ l]
      by_cases t : f (x i)=f (y i) <;> simp [log,common,t]
#print axioms threshold
end Siblings
