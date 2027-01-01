import BallotLaw
namespace Envelope
namespace Ballot
open Prune Leaves Attached Routed
variable {I : Nat → Prop} {H G : Row} {B K s a x y z c n k m T : Nat} {w : Word} {E : Extension}

def lead (I : Nat → Prop) (B : Nat) : Policy I B := fun _ => First _ _
def trail (I : Nat → Prop) (B : Nat) : Policy I B := fun _ => Last _ _

theorem clash (h : Bound I H B) (ia : I a) (o : Over I w) (ne : w≠[])
    (u : Best H (a::w) c n) :
    ¬ agrees (lead I B) (trail I B) H H := by
  have b : c<B := by
    obtain ⟨_,_,t,_,_⟩ := u.1
    exact (h.row _ _ _ t).2
  let s := n+(w.length+1)
  let W := wired I B s a
  let v := batch B s w
  have le : Legal I W := Attached.legal h ia
  obtain ⟨k,t⟩ := le.1
  let K := k+B
  have r : Room I W B K := ⟨le,Attached.late,by unfold K;omega,
    fun i f => by have := t i f;unfold K;omega⟩
  let F := route W B K
  have j : Form W B := form h ia
  have ov : Over (Vis I F) v := fun i t => .inr (.inl (inputs o i t))
  have l : 2≤v.length := by cases w <;> simp_all [v,test]
  have rr := routeRoom r h
  have d := liveCap r j
  have ok := allowed rr h ov d.1 d.2 l
  have safe : Safe (⟨_,_,ok,c,b⟩ : Ask I B) := fun _ g => cleanGrow rr g (clean r g j)
  let q : Valid I B := ⟨_,safe⟩
  have win : Picks (Path F H) v c := (price r h ia o ne b).mpr ⟨n,u,Nat.le_refl _⟩
  have pos : Chooses (First B c) (Path F H) v := win.2
  intro e
  have neg : Chooses (Last B c) (Path F H) v :=
    (clone rr h ov l (Last B c)).mp ((e q).mp ((clone rr h ov l (First B c)).mpr pos))
  obtain ⟨m,y,z⟩ := neg
  have lt : m<w.length+1+s := by
    rcases z _ _ (compete r h ia o ne) with a|⟨_,a,_⟩
    · exact a
    omega
  rcases classify r h ia o ne y with a|a|⟨_,i,p,d⟩
  · omega
  · omega
  have := u.2 c i p
  unfold Before at *
  unfold s at lt
  omega

#print axioms clash
end Ballot
end Envelope
