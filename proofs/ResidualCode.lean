import HiddenPrefix
namespace Envelope
namespace Residual
open Prefix MaxKey Copies
variable {H : Row} {I : Nat → Prop} {u v w : Word} {i j c B : Nat}

open Classical in
noncomputable def retained (H : Row) (I : Nat → Prop) (u : Word) (c : Nat) :=
  if Live H I u c then some (cost H u c - minimum H u) else none

noncomputable def code (H : Row) (I : Nat → Prop) (u : Word) :=
  (maxima H u, retained H I u)

theorem leastLive (l : 2 ≤ u.length) (p : Live H I u c) :
    ∃ i, Live H I u i ∧ cost H u i = minimum H u := by
  obtain ⟨_,j,h,e⟩ := minimumAt (feasible p)
  obtain ⟨i,n,b⟩ := attain (realize h)
  have t : Picks H u i := ⟨l,n,b⟩
  have y := ((pick l).mp t).2 j h
  have := (minimumAt (common b.1)).1
  unfold Before at y
  exact ⟨i,⟨[],by simp [Over],by simpa using t⟩,by omega⟩

theorem normalized (l : 2 ≤ u.length) (g : 2 ≤ v.length)
    (r : Match H I u v) (a : Live H I u c) :
    cost H u c + minimum H v = cost H v c + minimum H u := by
  obtain ⟨i,t,x⟩ := leastLive l a
  obtain ⟨j,p,y⟩ := leastLive g ((r.1 _).mp a)
  have := (minimumAt (feasible ((r.1 _).mp t))).1
  have := (minimumAt (feasible ((r.1 _).mpr p))).1
  have := r.2 c i a t
  have := r.2 c j a ((r.1 _).mpr p)
  omega

theorem retainedLaw (l : 2 ≤ u.length) (g : 2 ≤ v.length) :
    retained H I u = retained H I v ↔ Match H I u v := by
  classical
  constructor
  · intro e
    have q (i : Nat) : Live H I u i ↔ Live H I v i := by
      have z := congrFun e i
      by_cases a : Live H I u i <;> by_cases b : Live H I v i <;>
        simp [retained,a,b] at *
    have cross (i) (a : Live H I u i) :
        cost H u i + minimum H v = cost H v i + minimum H u := by
      have b := (q i).mp a
      have z := congrFun e i
      simp [retained,a,b] at z
      have := (minimumAt (feasible a)).1
      have := (minimumAt (feasible b)).1
      omega
    refine ⟨q,fun i j p t => ?_⟩
    have := cross i p
    have := cross j t
    omega
  intro t
  funext c
  by_cases a : Live H I u c
  · have b := (t.1 c).mp a
    have := normalized l g t a
    simp [retained,a,b]
    omega
  simp [retained,a,mt (t.1 _).mpr a]

theorem codeLaw {ok : Extension → Prop} (allow : ∀ E, Simple E → ok E)
    (h : Bound I H B) (s : Strict H I) (a : Over I u) (b : Over I v)
    (l : 2 ≤ u.length) (g : 2 ≤ v.length) :
    Full H I u v ok ↔ code H I u = code H I v := by
  rw [Residual.fullLaw allow h s a b l g]
  simp only [code,Prod.mk.injEq,retainedLaw l g]

def Aligned (H : Row) (I : Nat → Prop) (u v : Word) :=
  ∀ w, Over I w → ∀ c,
    (Picks H (u++w) c ↔ Picks H (v++w) c) ∧
    (Picks H (u++w) c →
      cost H (u++w) c + minimum H v = cost H (v++w) c + minimum H u)

theorem alignment (h : Bound I H B) (a : Over I u) (b : Over I v)
    (l : 2 ≤ u.length) (g : 2 ≤ v.length) :
    Match H I u v ↔ Aligned H I u v := by
  constructor
  · intro t w o c
    refine ⟨pure h (sound a b l g t Simple) o c,fun p => ?_⟩
    have := normalized l g t (c:=c) ⟨w,o,p⟩
    rw [added,added]
    omega
  intro t
  have shift (i : Nat) (z : Live H I u i) :
      cost H u i + minimum H v = cost H v i + minimum H u := by
    obtain ⟨w,o,p⟩ := z
    have e := (t w o i).2 p
    rw [added,added] at e
    omega
  refine ⟨fun i => ?_,fun i j p q => ?_⟩
  · exact ⟨fun ⟨w,o,p⟩ => ⟨w,o,(t w o i).1.mp p⟩,
      fun ⟨w,o,p⟩ => ⟨w,o,(t w o i).1.mpr p⟩⟩
  have := shift i p
  have := shift j q
  omega

#print axioms codeLaw
#print axioms alignment
end Residual
end Envelope
