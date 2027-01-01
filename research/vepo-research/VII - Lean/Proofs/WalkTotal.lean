import WalkVerify
namespace Envelope
namespace AuditWalk
variable {es : Edges} {D : Labels} {x y z a b c n m k : Nat} {w : Word}

abbrev Book := Nat → Sheet

def readBook (pairs : List (Nat × Sheet)) : Book :=
  fun i => (pairs.lookup i).getD []

def audit (es : Edges) (w : Word) (f : Book) :=
  w.all (fun x => check es x (f x))

def Checked (es : Edges) (w : Word) (f : Book) :=
  ∀ x ∈ w, Lists es x (f x)

def total (f : Book) (c : Nat) : Word → Option Nat
  | [] => some 0
  | x::xs => do
    let v ← labels (f x) c
    let u ← total f c xs
    return v+u

variable {f : Book}

theorem auditLaw : audit es w f=true ↔ Checked es w f := by
  simp [audit,List.all_eq_true,Checked,checkLaw]

theorem head (a : Checked es (x::w) f) : Accurate es x (labels (f x)) :=
  sound (spec.mp (a _ List.mem_cons_self)).2

theorem tail (a : Checked es (x::w) f) : Checked es w f :=
  fun _ m => a _ (List.mem_cons_of_mem _ m)

theorem add : total f c (x::w)=some n ↔
    ∃ j k, labels (f x) c=some j ∧ total f c w=some k ∧ n=j+k := by
  cases v : labels (f x) c <;> cases u : total f c w <;> simp [total,v,u,eq_comm]

theorem realize (a : Checked es w f) (v : total f c w=some n) : Sum (Walk es) w c n := by
  induction w generalizing n with
  | nil => simpa [total,Sum,eq_comm] using v
  | cons x xs ih =>
    obtain ⟨j,k,t,u,rfl⟩ := add.mp v
    exact ⟨_,_,((head a _ _).mp t).1,ih (tail a) u,rfl⟩

theorem below (a : Checked es w f) (u : Sum (Walk es) w c n) :
    ∃ m, total f c w=some m ∧ m≤n := by
  induction w generalizing n with
  | nil => exact ⟨0,rfl,Nat.zero_le _⟩
  | cons x xs ih =>
    obtain ⟨_,_,p,q,rfl⟩ := u
    obtain ⟨j,t,e⟩ := covers (head a) p
    obtain ⟨k,g,d⟩ := ih (tail a) q
    exact ⟨_,add.mpr ⟨j,k,t,g,rfl⟩,by omega⟩

#print axioms below
end AuditWalk
end Envelope
