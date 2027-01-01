import MenuThin
namespace Envelope
namespace LiteralTest
namespace Menus
open Duel Leaves Prune
variable {I : Nat → Prop} {E F : Extension} {H G : Row} {x c n d m B K : Nat} {w : Word}

theorem carryWin (a : agree I H G) (h : Separate I H E) (g : Separate I G E)
    (o : Over (Vis I E) w) (z : ∃ i∈w, I i)
    (p : Picks (Literal I E H) w c) : Picks (Literal I E G) w c := by
  obtain ⟨l,n,t,b⟩ := p
  have u := hit z h t
  have available : ∃ k, Sum (Literal I E G) w c k := by
    obtain ⟨ts,v,s,r,f,_,e⟩ := thin h h o u u t t
    have i : win I H ts c := ⟨by omega,n,f,fun d m m' => b d m (e _ _ _ m')⟩
    obtain ⟨_,k,q,_⟩ := (a ts v (s z) c).mp i
    exact ⟨k,e _ _ _ q⟩
  obtain ⟨k,q⟩ := available
  obtain ⟨d,m,j,y⟩ := attain q
  obtain ⟨ts,v,s,r,f,j',e⟩ := thin h g o u (hit z g j) t j
  have i : win I H ts c := ⟨by omega,n,f,fun d m m' => b d m (e _ _ _ m')⟩
  obtain ⟨_,w',q',b'⟩ := (a ts v (s z) c).mp i
  have r1 := b' _ _ j'
  have r2 := y _ _ (e _ _ _ q')
  unfold Before at r1 r2
  have : c=d := by omega
  subst d
  exact ⟨l,m,j,y⟩

theorem sufficient (a : agree I H G) : Raw I H G := by
  intro E _ h g w o z c
  exact ⟨carryWin a h g o z,carryWin (fun ts v t d => (a ts v t d).symm) g h o z⟩

#print axioms sufficient
end Menus
end LiteralTest
end Envelope
