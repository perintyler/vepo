import GateSafe
namespace Envelope
namespace ForkGate
open RankedFork AuditWalk Leaves ForkClass
variable {ids w u v : Word} {es : Edges} {I : Nat → Prop} {H : Row} {x y z a b c d i j k m n δ T : Nat}

open EmitGraph KeepTrial
variable {h B U : Nat} {r : Bool} {ws : List Word}

def emit (T δ i : Nat) (w : Word) : Packet :=
  ⟨(List.range' T (w.length+3+δ)).map fun x => (x,(build T δ w).parents x),ports T δ w,i⟩

theorem printed : Prints (build T δ w) (edges (emit T δ i w)) := by
  intro x y
  have t : x∈List.range' T (w.length+3+δ) ↔ (build T δ w).fresh x := by
    simp [build,base,List.mem_range'_1]
    omega
  simp only [edges,emit,List.mem_flatMap,List.mem_map,Prod.mk.injEq]
  constructor
  · rintro ⟨_,⟨a,b,rfl⟩,j,m,rfl,rfl⟩
    exact ⟨t.mp b,m⟩
  exact fun a => ⟨_,⟨x,t.mpr a.1,rfl⟩,y,a.2,rfl,rfl⟩

theorem rows : ((emit T δ i w).rows.map Prod.fst).Nodup ∧
    (emit T δ i w).rows.length=w.length+3+δ ∧
    Between T (T+(emit T δ i w).rows.length) (edges (emit T δ i w)) := by
  simp only [emit,List.map_map,Function.comp_def,List.length_map,List.length_range']
  refine ⟨?_,trivial,?_⟩
  · change (List.map id _).Nodup
    rw [List.map_id]
    exact List.nodup_range' 1
  intro x y m
  have f := ((printed (T:=T) (δ:=δ) (w:=w) (i:=i) _ _).mp m).1
  simp only [build,base] at f
  omega

theorem walk (g : Bound (visible ids) (expose ids es) T) (z : Isolated es T)
    (o : Over (visible ids) w) :
    Unreduced es (emit T δ i w) ∧
    (Accepts es (emit T δ i w) ↔ Picks (Path (build T δ w) (expose ids es)) (ports T δ w) i) := by
  have a : Matches ids es (build T δ w) (edges (emit T δ i w)) :=
    (separated printed (legal g o) (sep g late)).mpr
      (fun x f y m => False.elim ((Nat.not_le_of_gt (z x y m)) f.1))
  have t : Over (Vis (visible ids) (build T δ w)) (ports T δ w) :=
    fun _ m => .inr (fringe g o m).1
  exact ⟨(sameMaxima a t).trans (fixed g o),and_congr_right fun _ =>
    exists_congr fun _ => exactScore a t _ _⟩

def make (r : Bool) (T i : Nat) (w : Word) :=
  if r then emit T 1 i (w++w) else emit T 0 i w

theorem signal (g : Bound (visible ids) (expose ids es) T) (z : Isolated es T)
    (o : Over (visible ids) w) (t : 2≤w.length) (l : i<T) :
    Unreduced es (make r T i w) ∧ observe es (make r T i w)=Panel.bit es (cut i w) := by
  have b := Panel.bitLaw (es:=es) (r:=cut i w) o
  rw [and_iff_left (show 2≤(cut i w).word.length from t)] at b
  cases r
  · obtain ⟨a,p⟩ := walk (δ:=0) (i:=i) g z o
    exact ⟨a,Bool.eq_iff_iff.mpr ((truth a).trans (p.trans ((lexical g o t l).trans b.symm)))⟩
  have q : Over (visible ids) (w++w) := fun x u => (List.mem_append.mp u).elim (o x) (o x)
  obtain ⟨a,p⟩ := walk (δ:=1) (i:=i) g z q
  refine ⟨a,Bool.eq_iff_iff.mpr ((truth a).trans (p.trans ?_))⟩
  have len : 2≤(ports T 1 (w++w)).length := by simp [ports,tips];omega
  rw [Picks,and_iff_right len]
  exact (strict g o t l (Ballot.First T i)).trans b.symm

#print axioms rows
#print axioms walk
#print axioms signal
end ForkGate
end Envelope
