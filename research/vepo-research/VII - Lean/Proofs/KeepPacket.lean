import KeepWalk
namespace Envelope
namespace KeepTrial
open RankedFork AuditWalk Leaves ForkPlan EmitGraph Transcript
variable {ids xs : Word} {es ds gs : Edges} {a b i j x y c n m B d k e T U : Nat}

variable {r : Recipe} {p : Packet}

def Compatible (es : Edges) (r : Recipe) (T : Nat) :=
  ∀ x, (extension r T).fresh x → ∀ y, (x,y)∈es → y∈(extension r T).parents x

theorem localized (h : Below (visible ids) B) (u : B≤T) (v : ForkPlan.Valid ids B r)
    (g : Bound (visible ids) (expose ids es) T) :
    Matches ids es (extension r T) (edges (emit r T)) ↔ Compatible es r T := by
  have t := (request h v u).val.val.good
  exact separated emitted t.legal (sep g (range h v u).1)

theorem translated (h : Below (visible ids) B) (u : B≤T) (v : ForkPlan.Valid ids B r)
    (g : Bound (visible ids) (expose ids es) T) (l : Compatible es r T)
    (y : Pure (visible ids) (expose ids es) (row (visible ids) B i)) :
    Unreduced es (emit r T) ∧
    (Accepts es (emit r T) ↔
      Picks (Path (extension r T) (row (visible ids) B i)) (inputs r T) r.target) := by
  have a := (localized h u v g).mpr l
  have t := (request h v u).val.val.good
  have z : Attached.Allowed (visible ids) T (extension r T) (inputs r T) :=
    {t with late := (range h v u).1}
  have o : Over (Vis (visible ids) (extension r T)) (inputs r T) :=
    fun _ m => .inr (t.tips _ m).1
  have e := Envelope.extend (sep g z.late) (sep (RankedFork.bounded h) t.late) y t.many
  refine ⟨(sameMaxima a o).trans (Attached.fixed g z),?_⟩
  exact and_congr Iff.rfl (exists_congr (fun _ => (exactScore a o _ _).trans (e _ _)))

def observe (es : Edges) (p : Packet) := (WalkLayers.verify es p).getD false

theorem truth (z : Unreduced es p) : observe es p=true ↔ Accepts es p := by
  rw [←replayLaw z WalkLayers.yes]
  change (WalkLayers.verify es p).getD false=true ↔ WalkLayers.verify es p=some true
  cases WalkLayers.verify es p <;> simp

theorem transfer (h : Below (visible ids) B) (u : B≤T) (v : ForkPlan.Valid ids B r)
    (g : Bound (visible ids) (expose ids es) T) (l : Compatible es r T)
    (y : Pure (visible ids) (expose ids es) (row (visible ids) B i))
    (w : World (visible ids) B i) :
    observe es (emit r T)=reply ids B i (emit r T) := by
  obtain ⟨a,b⟩ := translated h u v g l y
  obtain ⟨c,d⟩ := printedLaw h w v u
  rw [Bool.eq_iff_iff]
  exact ((truth a).trans b).trans ((truth c).trans d).symm

#print axioms localized
#print axioms transfer
end KeepTrial
end Envelope
