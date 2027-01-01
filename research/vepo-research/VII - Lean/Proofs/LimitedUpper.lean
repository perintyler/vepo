import LimitedPass
namespace Envelope
namespace ForkLimited
open RankedFork AuditWalk ForkClass ForkHorizon
variable {ids w hs : Word} {es : Edges} {a b x y z c d i B h k m n : Nat} {tests : List Word}

theorem limits (g : Fits ids es i h) (t : 2≤k) (f : Passes ids es i h k)
    (a : Direct (visible ids) (expose ids es) i) :
    Limit (visible ids) (expose ids es) i k := by
  rintro x y u v d n ⟨_,p⟩
  have z := blocked f u v d p
  by_cases s : span i h k x y=k
  · rwa [s] at z
  obtain ⟨ag,hs,l,c⟩ := g
  have small : h≤2 ∧ 2<k := by
    simp only [span,short,Bool.and_eq_true,decide_eq_true_eq] at s
    split at s <;> omega
  obtain ⟨m,⟨b,bv,j,jv,r,w⟩,q⟩ := crossing (excludeParent c (localOnly ag a))
      (n:=n) ⟨x,u,y,v,d,p⟩
  have e := blocked f bv jv r w
  unfold Before span short at e
  simp only [Bool.and_eq_true,decide_eq_true_eq] at e
  split at e <;> omega

theorem sufficient (d : ids.Nodup) (m : Many (visible ids)) (t : 2≤k)
    (v : i∉ids) (r : i<B) : Certifies ids B i h k (schedule ids i h k) := by
  constructor
  · intro w e
    obtain ⟨x,u,y,b,_,rfl⟩ := shaped d t e
    obtain ⟨l,j⟩ := spans (i:=i) (h:=h) (a:=x) (b:=y) t
    rw [ask,size l]
    exact ⟨ports l u b,l,j⟩
  intro es g q
  have f := passed t v r q
  have a := stepOne m t v f
  exact enough unit v r a (limits g t f a)

#print axioms limits
#print axioms sufficient
end ForkLimited
end Envelope
