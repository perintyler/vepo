import ForkDecide
namespace Envelope
namespace ForkClass
open RankedFork AuditWalk KeepTrial
variable {ids w : Word} {es : Edges} {I : Nat → Prop} {H G : Row} {a b x y c d i B k m n : Nat}

variable {f : Book}

def jump (i y d : Nat) := max 2 (d + if i≤y then 1 else 0)

def jumps (ids : Word) (f : Book) (i : Nat) :=
  ids.flatMap fun x => ids.flatMap fun y =>
    if x=y then [] else ((table f x y).map (jump i y)).toList

def lengths (ids : Word) (es : Edges) (B i : Nat) :=
  let f := WalkLayers.book es ids
  if i<B then
    if direct ids es i then jumps ids f i else [2]
  else if noMeet ids f then [] else [2]

theorem jumpLaw (t : 2≤k) : k<jump i y d ↔ Before k i d y := by
  unfold jump Before
  split <;> omega

theorem jumpsLaw : n∈jumps ids f i ↔ ∃ x∈ids, ∃ y∈ids, x≠y ∧
    ∃ d, table f x y=some d ∧ jump i y d=n := by
  simp only [jumps,List.mem_flatMap]
  refine exists_congr fun x => and_congr_right fun _ =>
    exists_congr fun y => and_congr_right fun _ => ?_
  by_cases g : x=y
  · simp [g]
  simp [g,Option.map_eq_some_iff]

theorem lower (p : n∈lengths ids es B i) : 2≤n := by
  unfold lengths at p
  dsimp only at p
  split at p <;> split at p
  · obtain ⟨_,_,_,_,_,_,_,rfl⟩ := jumpsLaw.mp p
    exact Nat.le_max_left ..
  all_goals simp_all

theorem jumpLimit (a : Checked es ids f) (t : 2≤k) :
    (∀ n∈jumps ids f i, k<n) ↔ Limit (visible ids) (expose ids es) i k := by
  constructor
  · rintro b x y u v g n ⟨_,p⟩
    obtain ⟨d,h,l⟩ := covers (sound (spec.mp (a x u)).2) p
    have e := (jumpLaw t).mp (b _ (jumpsLaw.mpr ⟨x,u,y,v,g,d,h,rfl⟩))
    unfold Before at *
    omega
  intro b n q
  obtain ⟨x,u,y,v,g,d,h,rfl⟩ := jumpsLaw.mp q
  have p := ((sound (spec.mp (a x u)).2) y d).mp h
  exact (jumpLaw t).mpr (b x y u v g d ⟨u,p.1⟩)

#print axioms jumpLaw
#print axioms jumpLimit
end ForkClass
end Envelope
