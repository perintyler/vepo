import OrderDepth
namespace Envelope
namespace ForkPlan
open RankedFork OrderedDepth AuditWalk Leaves
variable {ids xs : Word} {a b i j x y c n m B d k e T : Nat}

inductive Ask
  | cut (a : Nat)
  | single (i : Nat)
  deriving Repr, DecidableEq

def test : Ask → Test
  | .cut a => RankedFork.high a
  | .single i => eqTo i

def options (ids xs : Word) := ids.map Ask.cut ++ xs.map Ask.single
def after (xs : Word) (q : Ask) (v : Bool) := part xs (test q) v
def better (ids xs : Word) (k : Nat) (q : Ask) :=
  decide (depth ids (after xs q false)<k ∧ depth ids (after xs q true)<k)
def pick (ids xs : Word) :=
  (options ids xs).find? (better ids xs (depth ids xs))

variable {q : Ask} {v : Bool}

theorem reduced (t : pick ids xs=some q) :
    q∈options ids xs ∧ ∀ v, depth ids (after xs q v)<depth ids xs := by
  have g := of_decide_eq_true (show better ids xs (depth ids xs) q=true from List.find?_some t)
  exact ⟨List.mem_of_find?_eq_some t,by rintro (_|_) <;> simp_all⟩

theorem viable (u : xs.Nodup) (l : 2≤xs.length) : ∃ q, pick ids xs=some q := by
  have p : 0<depth ids xs := Nat.pos_of_ne_zero (fun t =>
    Nat.not_le_of_gt l ((OrderedDepth.zero u).mp t))
  obtain ⟨k,h⟩ := Nat.exists_eq_succ_of_ne_zero (Nat.ne_of_gt p)
  have a := (same (ids:=ids) (k:=k+1) u).mp (by omega)
  rw [can,Bool.or_eq_true,decide_eq_true_eq] at a
  obtain ⟨t,w,z⟩ := List.any_eq_true.mp (a.resolve_left (by omega))
  obtain ⟨f,g⟩ := Bool.and_eq_true_iff.mp z
  have no : can ids k xs≠true := fun e => by have := (same u).mpr e;omega
  have v : ∃ q∈options ids xs, test q=t := by
    simp only [menu,List.mem_cons,List.mem_append,List.mem_map] at w
    rcases w with rfl|rfl|(⟨i,m,rfl⟩|⟨i,m,rfl⟩)
    · exact (no (by rwa [part,List.filter_eq_self.mpr (by simp)] at f)).elim
    · exact (no (by rwa [part,List.filter_eq_self.mpr (by simp)] at g)).elim
    · exact ⟨.single i,List.mem_append.mpr (.inr (List.mem_map.mpr ⟨i,m,rfl⟩)),rfl⟩
    exact ⟨.cut i,List.mem_append.mpr (.inl (List.mem_map.mpr ⟨i,m,rfl⟩)),rfl⟩
  obtain ⟨q,r,rfl⟩ := v
  have ok : better ids xs (depth ids xs) q=true := by
    have x := (same (xs:=after xs q false) (u.filter _)).mpr f
    have y := (same (xs:=after xs q true) (u.filter _)).mpr g
    exact decide_eq_true (by omega)
  cases e : pick ids xs with
  | none => exact (List.find?_eq_none.mp e q r ok).elim
  | some a => exact ⟨a,rfl⟩

#print axioms reduced
#print axioms viable
end ForkPlan
end Envelope
