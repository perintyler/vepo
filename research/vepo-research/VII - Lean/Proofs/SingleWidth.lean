import SingleRaw
namespace Envelope
namespace HistorySingle
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistorySharp
variable {on detour : Bool}

def probe (n : Nat) : Word := 1 :: List.replicate (n-1) 0

theorem profile (l : 3≤n) :
    (probe n).length=n ∧ Mark (probe n) 0 1 ∧ CoprimeCount (probe n) ∧
      Heavy (probe n) 1 ∧ Fits 2 (members (probe n)) := by
  have t : n-1≠0 := by omega
  have z : 1∉List.replicate (n-1) (0:Nat) := by simp [List.mem_replicate]
  refine ⟨by simp [probe];omega,by simp [Mark,probe,List.mem_replicate,t],⟨1,?_⟩,?_,?_⟩
  · simp [probe,List.count_eq_zero_of_not_mem z,Nat.Coprime]
  · intro x p e
    simp [probe,List.mem_replicate,e,t] at p
    subst x
    simp [probe];omega
  exact ⟨[0,1],by decide,fun i p => by simpa [members,probe,List.mem_replicate,t,or_comm] using p⟩

theorem byProbe (a : 2≤k) (l : 3≤width u) (z : realizes u (probe (width u))=false) :
    Transfer d k 1 1 (listed [u]) (listed [u]) ↔ width u≤d := by
  obtain ⟨r,p,m,h,ids,t,o⟩ := profile l
  exact HistorySingle.threshold p m h ⟨ids,Nat.le_trans t a,o⟩ r ((raw (by omega)).mp z)

theorem full (a : 2≤k) (l : 3≤width u) (b : ¬width u ∣ u.length) :
    Transfer d k 1 1 (listed [u]) (listed [u]) ↔ width u≤d := by
  obtain ⟨r,_,m,_⟩ := profile l
  exact byProbe a l ((raw (by omega)).mpr (HistorySingle.length m (by rwa [r])))

def skew : Word := [0,0,0,0,1,2,2,2,2]

theorem beyond :
    width skew ∣ skew.length ∧
    (Transfer d 2 1 1 (listed [skew]) (listed [skew]) ↔ 3≤d) :=
  ⟨by decide,byProbe (by decide) (by decide) (by decide +kernel)⟩

theorem family (a : 2≤k) (l : 3≤n) :
    Transfer d k 1 1 (listed [exampleWord n]) (listed [exampleWord n]) ↔ n≤d := by
  have h := exampleWidth (n:=n) (by omega)
  have j : ¬width (exampleWord n) ∣ (exampleWord n).length := by
    rw [h,exampleWord,List.length_cons,List.length_range,Nat.dvd_add_right (Nat.dvd_refl _)]
    exact Nat.not_dvd_of_pos_of_lt (by decide) (by omega)
  rw [HistorySingle.full a (by omega) j,h]

#print axioms profile
#print axioms byProbe
#print axioms full
#print axioms beyond
#print axioms family
end HistorySingle
end Envelope
