import BlockPrice
namespace Envelope
namespace Competition
open Prefix MaxKey Copies Residual
variable {H : Row} {I : Nat → Prop} {u v w z : Word} {i j m n B : Nat}

def Faces (H : Row) (I : Nat → Prop) (u : Word) (i j : Nat) :=
  ∃ w, Over I w ∧ Picks H (u++w) i ∧ Common H (u++w) j

def Edge (H : Row) (I : Nat → Prop) (u : Word) (i j : Nat) :=
  Faces H I u i j ∧ Faces H I u j i

theorem diagonal : Edge H I u i i ↔ Live H I u i := by
  constructor
  · rintro ⟨⟨w,o,p,_⟩,_⟩
    exact ⟨w,o,p⟩
  rintro ⟨w,o,p⟩
  have f : Faces H I u i i := ⟨w,o,p,((pick p.1).mp p).1⟩
  exact ⟨f,f⟩

theorem reaches (e : Edge H I u i j) : Live H I u i := by
  obtain ⟨⟨w,o,p,_⟩,_⟩ := e
  exact ⟨w,o,p⟩

theorem sameEdge (t : OldOnly H I u v) (e : Edge H I u i j) : Edge H I v i j := by
  obtain ⟨⟨w,o,p,r⟩,⟨z,s,q,f⟩⟩ := e
  have l := (t w o i).mp p
  have g := (t z s j).mp q
  exact ⟨⟨w,o,l,join.mpr ⟨feasible ⟨z,s,g⟩,(join.mp r).2⟩⟩,
    ⟨z,s,g,join.mpr ⟨feasible ⟨w,o,l⟩,(join.mp f).2⟩⟩⟩

theorem move (a : Over I u) (b : Over I v) (t : OldOnly H I u v)
    (o : Over I w) (r : Over I z) (p : Picks H (u++w) i) (f : Common H z i) :
    ∃ j, Picks H (u++(w++z)) j ∧ EqualAt H u v i j := by
  let m := cost H z i
  have start := (permPick (together u w (m+1))).mp (power p)
  obtain ⟨j,k,e⟩ := grow a b t (legal o _) r start f (Nat.lt_succ_self _) (m+1)
  obtain ⟨c,n,g⟩ := attain (realize (join.mpr ⟨((pick p.1).mp p).1,f⟩))
  have l := p.1
  have q : Picks H ((u++w)++z) c := ⟨by rw [List.length_append];omega,n,g⟩
  rw [List.append_assoc] at q
  have g' := (permPick (together u (w++z) (m+1))).mp (power q)
  have eq := Prune.uniquePick ((permPick ((together w z (m+1)).append_left (copies u (m+1)))).mp g') k
  subst c
  exact ⟨j,q,e⟩

theorem required (a : Over I u) (b : Over I v) (t : OldOnly H I u v)
    (e : Edge H I u i j) : EqualAt H u v i j := by
  obtain ⟨⟨w,o,p,r⟩,⟨z,s,q,f⟩⟩ := e
  obtain ⟨c,h,y⟩ := move a b t o s p (join.mp f).2
  obtain ⟨d,g,x⟩ := move a b t s o q (join.mp r).2
  have eq := Prune.uniquePick ((permPick (List.perm_append_comm.append_left u)).mp h) g
  subst d
  unfold EqualAt at *
  omega

#print axioms sameEdge
#print axioms required
end Competition
end Envelope
