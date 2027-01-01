import ReturnMiss
namespace Envelope
namespace ForkReturn
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
variable {A : Row} {q : Question ids T}
open ForkExit ForkSlots ForkWeight ForkSkew

variable (r : Route ids hs B i h T x y)
include r

theorem old (d : c≠y) (p : expose ids (loop ids hs B i y) a c n) :
    ∃ m, expose ids (graph ids B i) a (proxy hs i c) m ∧ m+deduct hs c≤n := by
  obtain ⟨u,t⟩ := p
  rcases time r u t with ⟨e,b⟩|⟨v,g⟩
  · subst c
    have m : a∉hs := fun p => (atRank.mp (r.available p)).2.2 u
    simp only [proxy,deduct,ite_eq_right m]
    exact ⟨0,⟨u,.start⟩,by omega⟩
  have f : expose ids (graph ids B i) a i 1 :=
    ⟨u,.step .start (RankedFork.edge.mpr ⟨r.lt,u,rfl⟩)⟩
  rcases List.mem_cons.mp v with e|e
  · subst c
    have z : i∉hs := fun p => (atRank.mp (r.available p)).2.1 rfl
    simp only [proxy,deduct,ite_eq_right z]
    exact ⟨1,f,by omega⟩
  have h := (List.mem_append.mp e).resolve_right fun s => d (List.mem_singleton.mp s)
  have j : i≠c := Ne.symm (atRank.mp (r.available h)).2.1
  simp [List.idxOf_cons,j] at g
  simp only [proxy,deduct,ite_eq_left h]
  exact ⟨1,f,by omega⟩


theorem via (d : c≠y) (p : alt q hs B i i y a c n) :
    ∃ m, ForkExit.base q B i a (proxy hs i c) m ∧ m+deduct hs c≤n := by
  induction p with
  | old v =>
    obtain ⟨m,g,t⟩ := old r d v
    exact ⟨m,.old g,t⟩
  | @self a f =>
    have v : a∉hs := fun e => Nat.not_le_of_gt (atRank.mp (r.available e)).1 (q.later _ f)
    simp only [proxy,deduct,ite_eq_right v]
    exact ⟨0,.self f,by omega⟩
  | step f u _ ih =>
    obtain ⟨m,g,t⟩ := ih d
    exact ⟨m+1,.step f u g,by omega⟩

theorem cheaper (d : c≠y) (p : Sum (alt q hs B i i y) w c n) :
    ∃ m, Sum (ForkExit.base q B i) w (proxy hs i c) m ∧ m+w.length*deduct hs c≤n := by
  induction w generalizing n with
  | nil => exact ⟨n,p,by simp⟩
  | cons a w ih =>
    obtain ⟨b,t,v,g,rfl⟩ := p
    obtain ⟨f,u,l⟩ := via r d v
    obtain ⟨z,e,m⟩ := ih g
    exact ⟨f+z,⟨f,z,u,e,rfl⟩,by rw [List.length_cons,Nat.succ_mul];omega⟩

theorem endpoint (s : Domain ids B i h)
    (e : ¬Exact (ForkExit.base q B i) (alt q hs B i i y) w) :
    ∃ n, Best (alt q hs B i i y) w y n ∧ ¬Sum (ForkExit.base q B i) w y n := by
  have f : ¬Exact (alt q hs B i i y) (ForkExit.base q B i) w :=
    fun v => e fun a m => (v a m).symm
  have a := gain (q:=q) r s
  obtain ⟨c,n,b⟩ := forced a f
  have t : ¬Sum (ForkExit.base q B i) w c n := fun p => f (preserve a b p)
  by_cases d : c=y
  · subst c
    exact ⟨n,b,t⟩
  obtain ⟨m,p,u⟩ := cheaper r d b.1
  have v := b.2 _ _ (sumCol (a _) p)
  unfold Before at v
  by_cases h : c∈hs
  · simp [deduct,h] at u
    have o : w=[] := List.length_eq_zero_iff.mp (by omega)
    subst w
    exact (t b.1).elim
  simp [deduct,h] at u
  simp only [proxy,ite_eq_right h] at p
  exact (t ((show m=n by omega) ▸ p)).elim

#print axioms old
#print axioms cheaper
#print axioms endpoint
end ForkReturn
end Envelope
