import LiteralFresh
namespace Envelope
namespace LiteralTest
open Duel Leaves Prune
variable {I : Nat → Prop} {E : Extension} {H G : Row} {B x y : Nat} {w : Word}

def Off (I : Nat → Prop) (H G : Row) :=
  ∀ x y, I x → I y → x≠y → (Reach H x y ↔ Reach G x y)

theorem see (h : Separate I H E) (i : I x) (d : x≠y) :
    y∈maxima (Literal I E H) [x,y] ↔ ¬Reach H x y := by
  classical
  simp [maxima,List.mem_eraseDups,d,Reach,original h i]

theorem recoverOff (h : Bound I H B) (g : Bound I G B) (e : Equivalent I H G) :
    Off I H G := by
  intro x y i j d
  have r := baseRoom I B
  have a := sep h r.late
  have b := sep g r.late
  have w : Over (Vis I empty) [x,y] := by simp [Over,Vis,i,j]
  have t := (e _ r.legal a b _ w).1
  have u : (¬Reach H x y) ↔ (¬Reach G x y) := by rw [← see a i d,← see b i d,t]
  exact ⟨fun a => Classical.byContradiction fun b => u.mpr b a,
    fun a => Classical.byContradiction fun b => u.mp b a⟩

theorem completeReach (p : Off I H G) : ReachEq I (closed I H) (closed I G) := by
  intro x y i j
  by_cases d : x=y
  · subst y
    exact iff_of_true ⟨0,Or.inr ⟨i,rfl,rfl⟩⟩ ⟨0,Or.inr ⟨i,rfl,rfl⟩⟩
  simpa [Reach,closed,Ne.symm d] using p x y i j d

theorem carry (h : Separate I H E) (p : Off I H G)
    (v : Vis I E x) (u : Vis I E y) (d : x≠y) :
    Reach (Literal I E H) x y → Reach (Literal I E G) x y := by
  rintro ⟨n,e⟩
  rcases v with i|f
  · have t := (original h i).mp e
    have j := Or.resolve_right u (h.2 _ _ _ t).2
    obtain ⟨k,m⟩ := (p _ _ i j d).mp ⟨n,t⟩
    exact ⟨k,Or.inl (.old m)⟩
  obtain ⟨k,m⟩ := pass (separated h) (fun r s a b => (completeReach p r s a b).mp)
    u (x:=x) ⟨n,lift e⟩
  exact ⟨k,(fresh f).mpr m⟩

theorem stable (h : Separate I H E) (g : Separate I G E) (p : Off I H G)
    (o : Over (Vis I E) w) :
    maxima (Literal I E H) w=maxima (Literal I E G) w := by
  apply List.filter_congr
  intro y m
  have j := o y (List.mem_eraseDups.mp m)
  apply Bool.eq_iff_iff.mpr
  simp only [decide_eq_true_eq]
  constructor
  · exact fun a x b d t => a _ b d (carry g (fun r s i u k => (p r s i u k).symm) (o x b) j d t)
  exact fun a x b d t => a _ b d (carry h p (o x b) j d t)

#print axioms recoverOff
#print axioms stable
end LiteralTest
end Envelope
