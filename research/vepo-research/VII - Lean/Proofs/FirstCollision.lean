import MassFloor
namespace Occupancy
open PairBound
variable {n k b : Nat} {T : Int} {f g : Row}

def pos (n i : Nat) := max (alt n i) 0
def neg (n i : Nat) := max (-(alt n i)) 0
def pad (s : Int) (i : Nat) := if i=1 then s else 0

theorem splitRows (k : Nat) : (fun i => pos k i-neg k i)=alt k ∧
    (fun i => pos k i+neg k i)=face k := by
  constructor
  · funext i; unfold pos neg; omega
  · funext i
    have := magnitude k i
    unfold pos neg face
    omega

theorem tight (k : Nat) :
    mass (k+2) (pos (k+2))=threshold k ∧ mass (k+2) (neg (k+2))=threshold k := by
  have a := subMass (k+2) (pos (k+2)) (neg (k+2))
  have b := addMass (k+2) (pos (k+2)) (neg (k+2))
  rw [(splitRows _).1,← one _ 0,rowBlind _ _ _ (by omega)] at a
  rw [(splitRows _).2,twice] at b
  omega

theorem extra (k : Nat) (s : Int) : mass (k+1) (pad s)=s := by
  unfold mass
  induction k with
  | zero => simp [sum,pad]
  | succ k ih => rw [sum,ih]; simp [pad]

theorem indistinguishable (k : Nat) (T : Int) (p : Row) :
    Match (k+1) T (fun i => pos (k+1) i+p i) (fun i => neg (k+1) i+p i) k := by
  intro b l
  have e (f g : Row) :
      forecast (k+1) T (fun i => f i-g i) b=
      forecast (k+1) T f b-forecast (k+1) T g b := by
    simp only [forecast,Int.sub_mul,sub]
  have d := e (fun i => pos (k+1) i+p i) (fun i => neg (k+1) i+p i)
  simp only [Int.add_sub_add_right] at d
  rw [(splitRows _).1,rowBlind _ _ _ (by omega)] at d
  omega

def Collision (k : Nat) (T : Int) :=
  ∃ f g, Valid k T f ∧ Valid k T g ∧ Match k T f g (k-1) ∧ ¬Same k f g

theorem firstCollision : Collision (k+2) T ↔ threshold k≤T := by
  constructor
  · exact fun ⟨_,_,a,b,c,d⟩ => floorMass a b c d
  · intro h
    let p := pad (T-threshold k)
    have w (i) : 0≤p i := by unfold p pad; split <;> omega
    have t : mass (k+2) p=T-threshold k := extra _ _
    refine ⟨_,_,⟨?_,?_⟩,⟨?_,?_⟩,indistinguishable (k+1) T p,?_⟩
    · intro i _; have := w i; unfold pos; omega
    · rw [addMass,t,(tight k).1]; omega
    · intro i _; have := w i; unfold neg; omega
    · rw [addMass,t,(tight k).2]; omega
    · intro same
      have e := same (k+2) (by omega) (Nat.le_refl _)
      have z := magnitude (k+2) (k+2)
      rw [corner] at z
      change pos (k+2) (k+2) + p (k+2)=neg (k+2) (k+2) + p (k+2) at e
      unfold pos neg at e
      omega

theorem singleton (p : Valid 1 T f) (q : Valid 1 T g) : Same 1 f g := by
  intro i l u
  have e : i=1 := by omega
  subst i
  have a := p.2
  have b := q.2
  simp [mass,sum] at a b
  omega
#print axioms firstCollision
#print axioms singleton
end Occupancy
