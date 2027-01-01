import BallotDouble
namespace Envelope
namespace Ballot
open Prune Leaves Attached Routed
variable {I : Nat → Prop} {H G : Row} {B K s a x y z c n k m T : Nat} {w : Word} {E : Extension}

theorem strict (r : Room I (wired I T s a) T K) (h : Bound I H B)
    (bt : B≤T) (ia : I a) (o : Over I w) (ne : w≠[]) (b : c<B)
    (p : Rule B c) (u : Best H (a::w) c n) (d : n+(w.length+1)<s) :
    Chooses p (Path (route (wired I T s a) T K) H) (batch T s w) := by
  have ht := raiseBound h bt
  refine ⟨_,upOld r ht ia o ne (by omega) u.1,fun y k v => ?_⟩
  rcases classify r ht ia o ne v with l|l|⟨_,j,t,e⟩
  · exact .inl (by omega)
  · exact .inl (by omega)
  have q := u.2 y j t
  obtain ⟨_,_,f,_,_⟩ := t
  rw [p.old y (h.row _ _ _ f).2]
  unfold Before at q
  omega

theorem necessary (r : Room I (wired I T s a) T K) (h : Bound I H B)
    (bt : B≤T) (ia : I a) (o : Over I w) (ne : w≠[]) (b : c<B)
    (p : Rule B c)
    (v : Chooses p (Path (route (wired I T s a) T K) H) (batch T s w)) :
    ∃ n, Best H (a::w) c n ∧ n+(w.length+1)≤s := by
  obtain ⟨n,u,_⟩ := (factor b).mp v
  exact (price r (raiseBound h bt) ia o ne (show c<T by omega)).mp
    ⟨by cases w <;> simp_all [batch,test],n,u⟩

abbrev twiceTail (a : Nat) (w : Word) := w++a::w
def cutoff (m : Nat) (w : Word) := m+m+1+((w.length+1)+(w.length+1))

theorem strictCut (r : Room I (wired I T s a) T K) (h : Bound I H B)
    (bt : B≤T) (ia : I a) (o : Over I w) (b : c<B)
    (p : Rule B c) (u : s=cutoff m w) :
    Chooses p (Path (route (wired I T s a) T K) H) (batch T s (twiceTail a w)) ↔
      ∃ n, Best H (a::w) c n ∧ n≤m := by
  have v : Over I (twiceTail a w) := by
    intro i t
    simp only [twiceTail,List.mem_append,List.mem_cons] at t
    rcases t with z|rfl|z
    · exact o i z
    · exact ia
    exact o i z
  have ne : twiceTail a w≠[] := by simp [twiceTail]
  have len : (twiceTail a w).length=w.length+(w.length+1) := by simp [twiceTail]
  unfold cutoff at u
  constructor
  · intro z
    obtain ⟨n,t,e⟩ := necessary r h bt ia v ne b p z
    obtain ⟨k,f,g⟩ := halve (w:=a::w) t
    exact ⟨k,f,by omega⟩
  rintro ⟨n,t,e⟩
  exact strict r h bt ia v ne b p (double t) (by omega)

#print axioms strictCut
end Ballot
end Envelope
