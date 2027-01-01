import ReplyAttempts
namespace Envelope
namespace ForkDual
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}

def arm (T x : Nat) := T+1+3*x
def mid (T x : Nat) := T+2+3*x
def top (T x : Nat) := T+3+3*x
def upper (w : Word) (T : Nat) := w.map (top T)
def raw (ids w : Word) (T : Nat) := ids.map (mid T) ++ upper w T
def nodes (ids w : Word) (T : Nat) := T :: (ids.map (arm T) ++ raw ids w T)
def build (ids w : Word) (T : Nat) : Extension where
  fresh x := x∈nodes ids w T
  parents x :=
    if x=T then [] else
    let j := x-(T+1)
    if j%3=0 then [T] else if j%3=1 then [j/3,arm T (j/3)] else
    (ids.filter (fun y => y≠j/3)).map (mid T)

theorem parts : (build ids w T).fresh x ↔ x=T ∨ (∃ y∈ids, arm T y=x) ∨
    (∃ y∈ids, mid T y=x) ∨ (∃ y∈w, top T y=x) := by
  simp [build,nodes,raw,upper]

theorem late : Late T (build ids w T) := by
  intro x f
  rcases parts.mp f with rfl|⟨_,_,rfl⟩|⟨_,_,rfl⟩|⟨_,_,rfl⟩ <;> simp [arm,mid,top] <;> omega

theorem armRow : (build ids w T).parents (arm T x)=[T] := by
  simp [build,show arm T x≠T by unfold arm;omega,show (arm T x-(T+1))%3=0 by unfold arm;omega]

theorem midRow : (build ids w T).parents (mid T x)=[x,arm T x] := by
  simp [build,show mid T x≠T by unfold mid;omega,show (mid T x-(T+1))%3=1 by unfold mid;omega,
    show (mid T x-(T+1))/3=x by unfold mid;omega]

theorem topRow : (build ids w T).parents (top T x)=
    (ids.filter (fun y => y≠x)).map (mid T) := by
  simp [build,show top T x≠T by unfold top;omega,show (top T x-(T+1))%3=2 by unfold top;omega,
    show (top T x-(T+1))/3=x by unfold top;omega]

theorem freshArm (p : x∈ids) : (build ids w T).fresh (arm T x) :=
  parts.mpr (.inr (.inl ⟨_,p,rfl⟩))

theorem freshMid (p : x∈ids) : (build ids w T).fresh (mid T x) :=
  parts.mpr (.inr (.inr (.inl ⟨_,p,rfl⟩)))

theorem freshTop (p : x∈w) : (build ids w T).fresh (top T x) :=
  parts.mpr (.inr (.inr (.inr ⟨_,p,rfl⟩)))

#print axioms late
end ForkDual
end Envelope
