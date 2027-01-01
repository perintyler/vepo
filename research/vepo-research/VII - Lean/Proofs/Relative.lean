import MaxAnswers
import Relay
namespace Envelope
namespace Prefix
open Copies MaxKey
variable {I : Nat → Prop} {H : Row} {E : Extension} {u v w : Word} {i j c B : Nat}

def Relative (H : Row) (u v : Word) :=
  (∀ i, Common H u i ↔ Common H v i) ∧
  ∀ i j, Common H u i → Common H u j →
    cost H u i + cost H v j = cost H v i + cost H u j

def Raw (H : Row) (I : Nat → Prop) (u v : Word) (ok : Extension → Prop) :=
  ∀ E, Legal I E → Separate I H E → ok E → ∀ w, Over (fun x => I x ∨ E.fresh x) w →
    ∀ c, Picks (Path E H) (u++w) c ↔ Picks (Path E H) (v++w) c

def Small (n : Nat) (E : Extension) := Arms.Size E n ∧ Arms.Binary E

theorem visible (s : Separate I H E) (a : I i) :
    Reach (Path E H) i c ↔ Reach H i c := by
  simp only [Reach,fromOld s a]

theorem unchanged (s : Separate I H E) (a : I i) :
    dist (Path E H) i c = dist H i c := by
  by_cases g : Reach H i c
  · have l := shortest g
    have t := shortest ((visible s a).mpr g)
    exact Nat.le_antisymm (t.2 _ (.old l.1)) (l.2 _ ((fromOld s a).mp t.1))
  have z := mt (visible s a).mp g
  simp [dist,z,g]

theorem oldCommon (s : Separate I H E) (o : Over I u) :
    Common (Path E H) u c ↔ Common H u c :=
  ⟨fun h x a => (visible s (o x a)).mp (h x a),fun h x a => (visible s (o x a)).mpr (h x a)⟩

theorem oldCost (s : Separate I H E) (o : Over I u) (c : Nat) :
    cost (Path E H) u c = cost H u c := by
  unfold cost
  exact congrArg List.sum (List.map_congr_left (fun x m => unchanged s (o x m)))

theorem right (r : Relative H u v) (w : Word) : Relative H (u++w) (v++w) := by
  refine ⟨fun i => by rw [join,join,r.1 i],?_⟩
  intro i j a b
  have := r.2 i j (join.mp a).1 (join.mp b).1
  simp only [added]
  omega

theorem lift (s : Separate I H E) (a : Over I u) (b : Over I v) (r : Relative H u v) :
    Relative (Path E H) u v := by
  refine ⟨fun i => by rw [oldCommon s a,oldCommon s b,r.1 i],?_⟩
  intro i j p q
  rw [oldCost s a,oldCost s a,oldCost s b,oldCost s b]
  exact r.2 i j ((oldCommon s a).mp p) ((oldCommon s a).mp q)

theorem agree (l : 2 ≤ u.length) (g : 2 ≤ v.length) (r : Relative H u v) (c : Nat) :
    Picks H u c ↔ Picks H v c := by
  rw [pick l,pick g]
  constructor
  · rintro ⟨a,t⟩
    refine ⟨(r.1 _).mp a,fun i y => ?_⟩
    have h := (r.1 i).mpr y
    have z := r.2 c i a h
    have := t i h
    unfold Before at *
    omega
  rintro ⟨a,t⟩
  have h := (r.1 _).mpr a
  refine ⟨h,fun i y => ?_⟩
  have z := r.2 c i h y
  have := t i ((r.1 _).mp y)
  unfold Before at *
  omega

theorem sufficient (a : Over I u) (b : Over I v) (l : 2 ≤ u.length) (g : 2 ≤ v.length)
    (r : Relative H u v) (ok : Extension → Prop) : Raw H I u v ok := by
  intro E _ s _ w _ c
  exact agree (by simp;omega) (by simp;omega) (right (lift s a b r) w) c

#print axioms sufficient
end Prefix
end Envelope
