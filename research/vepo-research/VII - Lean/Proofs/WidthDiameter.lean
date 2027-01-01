import WidthHistory
namespace Envelope
namespace Width
open Winners Copies Duel
variable {ids ls rs : Word} {T U : Table} {H G : Row} {I : Nat → Prop} {i k d B : Nat}

def rank (d r : Nat) := min d (max 1 r)

theorem short (h : Valid H I T) (g : Valid G I U) (l : Listed I H ids ls)
    (r : Listed I G ids rs) (p : Brief.Prices T ids k) (q : Brief.Prices U ids k)
    (a : 2≤k) (win : Residual.Live (joint H G) I [] (2*i+1)) :
    ∃ w, Over I w ∧ 2≤w.length ∧ Few w (rank ids.length rs.length) ∧
      w.length ≤ Exterior.Packing.cap (rank ids.length rs.length) k ∧ ¬Improves H G w := by
  obtain ⟨us,b,c,zs,t⟩ := small h g l r win
  have length : us.length ≤ rank ids.length rs.length :=
    Nat.le_min.mpr ⟨Nat.le_trans b.length_le (List.length_filter_le ..),c⟩
  have e : Counts.Short.Cap us k (contest T U rs i) := by
    intro C m x u
    have z := Brief.problemSize (Brief.mixed p q) a (i:=2*i+1) C m x u
    exact ⟨z.1,fun _ v => z.2 _ (b.subset v)⟩
  obtain ⟨vs,v,j,y⟩ := Exterior.Packing.formula t e (by omega)
  obtain ⟨o,f,z⟩ := escapes h g l r b.subset v
  refine ⟨_,o,f,⟨us,sub,length⟩,?_,z⟩
  rw [Brief.count j]
  exact Nat.le_trans y (Exterior.Packing.mono length (by omega))

theorem block (h : Valid H I T) (g : Valid G I U) (l : Listed I H ids ls)
    (r : Listed I G ids rs) (p : Brief.Prices T ids k) (q : Brief.Prices U ids k)
    (a : 2≤k) (b : rs.length ≤ d)
    (t : Length.ExactTo I H G (Exterior.Packing.cap (rank ids.length d) k)) : NoWin I H G := by
  intro i y
  obtain ⟨w,o,m,_,v,z⟩ := short h g l r p q a y
  have f : rank ids.length rs.length ≤ rank ids.length d := by unfold rank;omega
  have e := t w o m (Nat.le_trans v (Exterior.Packing.mono f (by omega)))
  apply z
  intro j n s
  obtain ⟨x,c,g⟩ := attain s
  exact ⟨x,c,((e x c).mp g).1,g.2 _ _ s⟩

theorem cutoff (h : Valid H I T) (g : Valid G I U) (l : Listed I H ids ls)
    (r : Listed I G ids rs) (p : Brief.Prices T ids k) (q : Brief.Prices U ids k)
    (a : 2≤k) (b : Bound I H B) (c : Bound I G B) :
    Substitutable I H G ↔ Length.SameTo I H G
      (Diameter.cutoff (rank ids.length (max ls.length rs.length)) k) := by
  refine ⟨fun t E z u v w o _ => t E z u v w o,fun t => ?_⟩
  obtain ⟨e,y⟩ := (Length.boundedLaw b c (Nat.le_max_left ..)).mp t
  have f : Length.ExactTo I H G
      (Exterior.Packing.cap (rank ids.length (max ls.length rs.length)) k) :=
    fun _ o m v => y _ o m (Nat.le_trans v (Nat.le_max_right ..))
  exact (Duel.history b c).mpr ⟨e,pureLaw.mpr ⟨block h g l r p q a (Nat.le_max_right ..) f,
    block g h r l q p a (Nat.le_max_left ..) (fun _ o m v i n => (f _ o m v i n).symm)⟩⟩

#print axioms short
#print axioms cutoff
end Width
end Envelope
