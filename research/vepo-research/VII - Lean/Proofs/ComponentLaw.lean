import ComponentKey
namespace Envelope
namespace Competition
open Prefix MaxKey Copies Residual
variable {H : Row} {I : Nat → Prop} {u v w z : Word} {i j m n B : Nat}

theorem contents (e : key H I u = key H I v) (p : Live H I u i) :
    Live H I v i ∧ label (Edge H I u) i = label (Edge H I v) i ∧
    EqualAt H u v i (label (Edge H I u) i) := by
  have t := congrFun e i
  by_cases q : Live H I v i
  · simp only [key,ite_eq_left p,ite_eq_left q,Option.some.injEq,Prod.mk.injEq] at t
    refine ⟨q,t.1,?_⟩
    have a := t.2
    rw [← t.1] at a
    unfold EqualAt
    omega
  simp [key,p,q] at t

theorem onEdge (e : key H I u = key H I v) (p : Edge H I u i j) :
    EqualAt H u v i j := by
  have a := (contents e (reaches p)).2.2
  have b := (contents e (reaches (i:=j) (j:=i) (u:=u) (I:=I) (H:=H) ⟨p.2,p.1⟩)).2.2
  rw [labels p] at a
  unfold EqualAt at *
  omega

theorem keyLaw (a : Over I u) (b : Over I v) (l : 2 ≤ u.length) (g : 2 ≤ v.length) :
    OldOnly H I u v ↔ key H I u = key H I v := by
  refine ⟨canonical a b l g,fun e => (exactLaw a b l g).mpr ⟨?_,?_⟩⟩
  · exact fun _ => ⟨fun p => (contents e p).1,fun q => (contents e.symm q).1⟩
  rintro i j (f|f)
  · exact onEdge e f
  exact (onEdge e.symm f).symm

theorem noForkKey (h : Bound I H B) (s : Strict H I)
    (a : Over I u) (b : Over I v) (l : 2 ≤ u.length) (g : 2 ≤ v.length) :
    Full H I u v NoFork ↔ maxima H u = maxima H v ∧ key H I u = key H I v := by
  rw [unaryFull h s a b l g,keyLaw a b l g]

theorem stable (a : Over I u) (b : Over I v) (l : 2 ≤ u.length) (g : 2 ≤ v.length)
    (e : key H I u = key H I v) (o : Over I w) :
    key H I (u++w) = key H I (v++w) := by
  apply (keyLaw (overAppend a o) (overAppend b o) (by simp;omega) (by simp;omega)).mp
  intro z t c
  rw [List.append_assoc,List.append_assoc]
  exact (keyLaw a b l g).mpr e _ (overAppend o t) c

#print axioms keyLaw
#print axioms noForkKey
#print axioms stable
end Competition
end Envelope
