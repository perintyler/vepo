import EndPattern
namespace EndTrim
open scoped Classical
variable {X : Type} {R : X → Nat → Nat → Prop} {x : X} {i j a b : Nat}

variable {d h k n : Nat} {ms ns : List Bool} {w u v : Word}

def cube : Word → List Word
  | [] => [[]]
  | false::m => (cube m).map (false::·)
  | true::m => (cube m).map (false::·) ++ (cube m).map (true::·)

theorem cubeLaw : w∈cube v ↔ Below w v := by
  induction v generalizing w with
  | nil => cases w <;> simp [cube,Below]
  | cons b v ih =>
    match w with
    | [] => cases b <;> simp [cube,Below]
    | a::_ => cases b <;> cases a <;> simp [cube,Below,ih]

theorem separateBits (v : Word) : (cube v).Nodup := by
  induction v with
  | nil => simp [cube]
  | cons b v ih =>
    have u (c : Bool) : ((cube v).map (c::·)).Nodup :=
      List.Pairwise.map _ (fun _ _ e z => e (List.cons.inj z).2) ih
    cases b
    · exact u false
    rw [cube,List.nodup_append]
    refine ⟨u _,u _,?_⟩
    rintro x m y n rfl
    simp at m n
    grind

def meet : Word → Word → Word
  | x::xs, y::ys => (x && y)::meet xs ys
  | _, _ => []

theorem meetLaw (h : u.length=v.length) :
    w∈cube (meet u v) ↔ w∈cube u ∧ w∈cube v := by
  simp only [cubeLaw]
  induction u generalizing v w with
  | nil =>
    cases v <;> simp [meet] at h ⊢
  | cons a u ih =>
    cases v with
    | nil => simp at h
    | cons b v =>
      cases w <;> simp only [meet,Below,Bool.and_eq_true,ih (by simpa using h)] <;> grind

theorem cubeSize (v : Word) : (cube v).length=2^(v.count true) := by
  induction v with
  | nil => rfl
  | cons b v ih =>
    cases b <;> simp [cube,ih ,Nat.pow_succ,Nat.mul_two]

theorem dimension (p : Pattern ms d v) : v.count true=ms.count true := by
  induction p <;> simp_all

#print axioms meetLaw
end EndTrim
