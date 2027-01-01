import RelayPrice
namespace Envelope
namespace Routed
open Prune Leaves Attached
variable {I : Nat → Prop} {H G : Row} {B K s a x y z c n k m T : Nat} {w : Word} {E : Extension}

theorem price (r : Room I (wired I B s a) B K) (h : Bound I H B)
    (ia : I a) (o : Over I w) (ne : w≠[]) (b : c<B) :
    Picks (Path (route (wired I B s a) B K) H) (batch B s w) c ↔
      ∃ m, Best H (a::w) c m ∧ m+(w.length+1)≤s := by
  constructor
  · rintro ⟨_,n,t,u⟩
    have v := u _ _ (compete r h ia o ne)
    unfold Before at v
    rcases classify r h ia o ne t with d|d|⟨_,m,d,e⟩
    · omega
    · omega
    refine ⟨m,⟨d,fun z k y => ?_⟩,by omega⟩
    have l : z<B := by
      obtain ⟨_,_,p,_,_⟩ := y
      exact (h.row _ _ _ p).2
    have := u _ _ (upOld r h ia o ne l y)
    unfold Before at *
    omega
  rintro ⟨m,⟨t,u⟩,v⟩
  refine ⟨by cases w <;> simp_all [batch,test],_,upOld r h ia o ne b t,fun d k y => ?_⟩
  rcases classify r h ia o ne y with z|z|⟨_,l,z,e⟩
  · unfold Before;omega
  · unfold Before;omega
  have := u _ _ z
  unfold Before at *
  omega

theorem threshold (r : Room I (wired I B s a) B K) (h : Bound I H B)
    (ia : I a) (o : Over I w) (ne : w≠[]) (b : c<B) (p : s=m+(w.length+1)) :
    Picks (Path (route (wired I B s a) B K) H) (batch B s w) c ↔
      ∃ k, Best H (a::w) c k ∧ k≤m := by
  rw [price r h ia o ne b]
  exact exists_congr fun k => and_congr_right fun _ => by omega

#print axioms price
#print axioms threshold
end Routed
end Envelope
