import ForkProbes
namespace Envelope
namespace ForkClass
open RankedFork AuditWalk KeepTrial
variable {ids w : Word} {es : Edges} {I : Nat → Prop} {H G : Row} {a b x y c d i B k m n : Nat}

def Disjoint (I : Nat → Prop) (H : Row) :=
  ∀ x y, I x → I y → x≠y → ∀ c, Reach H x c → ¬Reach H y c

theorem common (r : UnitRows I H) (m : Many I) (v : ¬I i) (s : i<B) :
    Pure I H (row I B i) ↔ Direct I H i ∧ Apart I H := by
  constructor
  · intro p
    have g : Through I H (row I B i) 2 := fun w o h _ => p w o h
    exact ⟨((criterion r m v s (Nat.le_refl 2)).mp g).1,
      fun x y u z d a => rowApart v x y u z d (reachOfPure r p u z a)⟩
  intro b w o l
  exact enough r v s b.1 (unlimited b.2) w o l (Nat.le_refl _)

theorem missing (a : Disjoint I H) (o : Over I w) (p : Mixed w) : ¬Sum H w c n := by
  intro s
  obtain ⟨x,u,y,v,d⟩ := p
  obtain ⟨_,b,_⟩ := entry s u
  obtain ⟨_,h,_⟩ := entry s v
  exact a x y (o _ u) (o _ v) d c ⟨_,b⟩ ⟨_,h⟩

theorem empty : Disjoint I (row I B B) := by
  rintro x y _ _ d c ⟨_,_,u⟩ ⟨_,_,v⟩
  omega

theorem independent (r : UnitRows I H) :
    Pure I H (row I B B) ↔ Disjoint I H := by
  constructor
  · rintro p x y u v d c ⟨a,h⟩ ⟨b,g⟩
    have s : Sum H [x,y] c (a+b) := ⟨a,b,h,⟨b,0,g,rfl,rfl⟩,rfl⟩
    obtain ⟨z,n,q⟩ := attain s
    have o : Over I [x,y] := ports (Nat.le_refl 2) u v
    exact missing empty o (both (Nat.le_refl 2) d) ((p _ o (by simp) z n).mp q).1
  intro b w o l
  by_cases a : Mixed w
  · exact fun _ _ => ⟨fun p => (missing b o a p.1).elim,fun p => (missing empty o a p.1).elim⟩
  cases w with
  | nil => simp at l
  | cons x w =>
    exact equalAt (constant r o a List.mem_cons_self) (constant rowUnit o a List.mem_cons_self)

#print axioms common
#print axioms independent
end ForkClass
end Envelope
