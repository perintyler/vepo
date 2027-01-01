import Cells
namespace Envelope
namespace Cells

abbrev Vec := Nat → Nat
def axes (v : Word) (x : Nat) := x ∈ v

def Lex (f g : Vec) : Word → Prop
  | [] => True
  | x::xs => f x < g x ∨ (f x = g x ∧ Lex f g xs)

theorem lexLeast (v : Word) (P : Vec → Prop) (a : ∃ f, P f) :
    ∃ f, P f ∧ ∀ g, P g → Lex f g v := by
  induction v generalizing P with
  | nil =>
    obtain ⟨f,t⟩ := a
    exact ⟨f,t,fun _ _ => trivial⟩
  | cons x xs ih =>
    obtain ⟨f,t⟩ := a
    obtain ⟨j,⟨g,u,h⟩,lo⟩ :=
      least (p := fun n => ∃ g, P g ∧ g x=n) ⟨f x,f,t,rfl⟩
    obtain ⟨q,⟨b,e⟩,m⟩ := ih (fun p => P p ∧ p x=j) ⟨g,u,h⟩
    refine ⟨q,b,fun r z => ?_⟩
    have := lo _ ⟨r,z,rfl⟩
    by_cases d : r x=j
    · exact Or.inr ⟨e.trans d.symm,m r ⟨z,d⟩⟩
    · exact Or.inl (by omega)

theorem antisymm {f g : Vec} {v : Word} (a : Lex f g v) (b : Lex g f v) :
    ∀ x ∈ v, f x=g x := by
  induction v with
  | nil => simp
  | cons x xs ih =>
    rw [Lex] at a b
    rcases a with l|⟨e,m⟩ <;> rcases b with l'|⟨e',m'⟩ <;> try omega
    exact fun i t => (List.mem_cons.mp t).elim (by rintro rfl; exact e) (ih m m' i)

variable {I : Nat → Prop} {H G : Row} {c x n : Nat} {v : Word}

def entry (I : Nat → Prop) (H : Row) (f : Vec) : Row :=
  fun i j n => Active I H i j ∧ n=f i

def Allowed (I : Nat → Prop) (H : Row) (c : Nat) (f : Vec) :=
  Fits I H (entry I H f) c ∧ ∀ x, ¬ Active I H x c → f x=0

theorem existsVec (I : Nat → Prop) (H : Row) (c : Nat) :
    ∃ f, Allowed I H c f := by
  classical
  have avail : ∀ x, Active I H x c → ∃ n, trim I H x c n :=
    fun _ a => forced (preserve I H) a
  let f : Vec := fun x => if h : Active I H x c then Classical.choose (avail x h) else 0
  refine ⟨f,replace (columnTest.mp (preserve I H) c) ?_,fun x e => by simp [f,e]⟩
  intro x n
  by_cases a : Active I H x c
  · have t : trim I H x c (f x) := by
      simp only [f,dite_eq_left a]
      exact Classical.choose_spec (avail x a)
    refine ⟨fun u => u.2.symm ▸ t,fun s => ⟨a,?_⟩⟩
    exact Nat.le_antisymm (s.2.2 _ t.2.1) (t.2.2 _ s.2.1)
  · simp [entry,trim,a]

noncomputable def chooseVec (v : Word) (H : Row) (c : Nat) :=
  Classical.choose (lexLeast v (Allowed (axes v) H c) (existsVec _ _ _))

theorem chosen (v : Word) (H : Row) (c : Nat) :
    Allowed (axes v) H c (chooseVec v H c) ∧
      ∀ g, Allowed (axes v) H c g → Lex (chooseVec v H c) g v :=
  Classical.choose_spec (lexLeast v _ (existsVec (axes v) H c))

theorem uniqueVec {f g : Vec} (a : Allowed (axes v) H c f) (b : Allowed (axes v) H c g)
    (u : Lex f g v) (t : Lex g f v) : f=g := by
  funext x
  by_cases e : x ∈ v
  · exact antisymm u t x e
  have h : ¬ Active (axes v) H x c := by
    rintro ⟨_,o,_,z⟩
    exact e (o x z)
  exact (a.2 x h).trans (b.2 x h).symm

noncomputable def normal (v : Word) (H : Row) : Row :=
  fun x c n => Active (axes v) H x c ∧ n=chooseVec v H c x

theorem valid (v : Word) (H : Row) : Pure (axes v) H (normal v H) :=
  columnTest.mpr fun c => replace (chosen v H c).1.1 (fun _ _ => Iff.rfl)

theorem activeEq (a : Pure I H G) : Active I H = Active I G := by
  funext x c
  apply propext
  unfold Active Picks
  exact exists_congr fun w => and_congr_right fun o =>
    and_congr_left fun _ => and_congr_right fun l => exists_congr fun n => a w o l c n

theorem allowedEq (a : Pure I H G) (c : Nat) : Allowed I H c = Allowed I G c := by
  funext f
  apply propext
  unfold Allowed Fits entry
  rw [activeEq a]
  apply and_congr_left
  intro _
  apply forall_congr'
  intro w
  apply forall_congr'
  intro o
  apply forall_congr'
  intro l
  have z := a w o l; unfold Exact at z; simp only [z]

theorem canonical :
    normal v H = normal v G ↔ Pure (axes v) H G := by
  constructor
  · intro e w o l i n
    have a := valid v H w o l i n
    rw [e] at a
    exact a.trans (valid v G w o l i n).symm
  · intro a
    funext x c n
    have s := chosen v H c
    have t := chosen v G c
    rw [allowedEq a c] at s
    have u := uniqueVec s.1 t.1 (s.2 _ t.1) (t.2 _ s.1)
    unfold normal
    rw [activeEq a,u]

theorem bounded (o : Over (axes v) w) (l : 2 ≤ w.length)
    (b : Best H w c n) (e : x ∈ w) : chooseVec v H c x ≤ n := by
  obtain ⟨_,⟨_,rfl⟩,t⟩ := site ((valid v H w o l c n).mp b).1 e
  exact t

#print axioms valid
#print axioms uniqueVec
#print axioms canonical
#print axioms bounded
end Cells
end Envelope
