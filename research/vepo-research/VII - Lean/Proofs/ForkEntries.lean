import KeepCheck
namespace Envelope
namespace ForkClass
open RankedFork AuditWalk KeepTrial
variable {ids w : Word} {es : Edges} {I : Nat → Prop} {H G : Row} {a b x y c d i B k m n : Nat}

def Mixed (w : Word) := ∃ x∈w, ∃ y∈w, x≠y

def Direct (I : Nat → Prop) (H : Row) (i : Nat) :=
  (∀ x, I x → H x i 1) ∧
  ∀ x y, I x → I y → x≠y → ∀ c, ¬I c → H x c 1 → H y c 1 → i≤c

def Limit (I : Nat → Prop) (H : Row) (i k : Nat) :=
  ∀ x y, I x → I y → x≠y → ∀ n, H x y n → Before k i n y

def Apart (I : Nat → Prop) (H : Row) :=
  ∀ x y, I x → I y → x≠y → ¬Reach H x y

def Through (I : Nat → Prop) (H G : Row) (k : Nat) :=
  ∀ w, Over I w → 2≤w.length → w.length≤k → Exact H G w

theorem entry (s : Sum H w c n) (m : x∈w) : ∃ a, H x c a ∧ a≤n := by
  induction w generalizing n with
  | nil => contradiction
  | cons y w ih =>
    obtain ⟨a,b,p,q,rfl⟩ := s
    rcases List.mem_cons.mp m with rfl|v
    · exact ⟨_,p,by omega⟩
    obtain ⟨_,r,_⟩ := ih q v
    exact ⟨_,r,by omega⟩

theorem ones (r : UnitRows I H) (o : Over I w) (v : ¬I c) (s : Sum H w c n) :
    w.length≤n ∧ (n=w.length → ∀ x∈w, H x c 1) := by
  induction w generalizing n with
  | nil => simp
  | cons y w ih =>
    obtain ⟨a,b,p,q,rfl⟩ := s
    have t : a≠0 := by
      intro e
      subst a
      exact v ((r.zero _ _ p) ▸ o y List.mem_cons_self)
    have u := ih (fun _ h => o _ (List.mem_cons_of_mem _ h)) q
    rw [List.length_cons]
    refine ⟨by omega,fun e x m => ?_⟩
    rcases List.mem_cons.mp m with rfl|g
    · rwa [show a=1 by omega] at p
    exact u.2 (by omega) _ g

theorem flat (v : ∀ x∈w, H x c n) : Sum H w c (w.length*n) := by
  induction w with
  | nil => simp [Sum]
  | cons y w ih =>
    exact ⟨n,_,v y List.mem_cons_self,ih (fun _ m => v _ (List.mem_cons_of_mem _ m)),
      by simp [Nat.add_mul,Nat.add_comm]⟩

theorem diff (p : Mixed w) (c : Nat) : ∃ x∈w, x≠c := by
  obtain ⟨x,h,y,g,d⟩ := p
  by_cases f : x=c
  · exact ⟨y,g,by omega⟩
  exact ⟨x,h,f⟩

#print axioms entry
#print axioms ones
end ForkClass
end Envelope
