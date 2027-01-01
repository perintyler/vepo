import KeepStart
namespace Envelope
namespace KeepTrial
open RankedFork AuditWalk Leaves ForkPlan EmitGraph Transcript
variable {ids xs : Word} {es ds gs : Edges} {a b i j x y c n m B d k e T U : Nat}

variable {store : Store} {mask : List Bool} {t : PlanTree}

def Performs (store : Store) (es : Edges) (t : PlanTree) (i e k : Nat) :=
  ∀ mask : List Bool, mask.count true≤e →
    let out := (accumulate store t es mask).1
    out.1=i ∧ out.2.length≤k

theorem allMasks {f : Packet → Bool} :
    Retry.Robust f i t e k ↔ ∀ mask : List Bool, mask.count true≤e →
      (simulate f t mask).1=i ∧ (simulate f t mask).2.length≤k := by
  refine ⟨fun z _ m => robust z m,?_⟩
  induction t generalizing e k with
  | stop x => exact fun h => (h [] (by simp)).1
  | ask p next ih =>
    intro h
    cases k with
    | zero => simpa [simulate] using (h [] (by simp)).2
    | succ k =>
      constructor
      · apply ih
        intro m v
        simpa [simulate] using h (false::m) (by simpa using v)
      intro pos
      apply ih
      intro m v
      simpa [simulate] using h (true::m) (by simp;omega)

theorem fixed (h : Below (visible ids) B) (w : World (visible ids) B i)
    (a : Ready ids B i T es) (s : Safe ids B T t) (c : Good ids B store) :
    Performs store es t i e k ↔ Retry.Robust (reply ids B i) i t e k := by
  rw [allMasks]
  unfold Performs
  exact forall_congr' fun _ => forall_congr' fun _ => by rw [(trace h w a s c).1]

theorem optimum (d : Domain ids B xs) (c : Good ids B store) :
    (∃ t, Safe ids B (max B T) t ∧ ∀ i∈xs, ∀ es, Ready ids B i (max B T) es →
      Performs store es t i e k) ↔ OrderedDepth.trials ids xs e≤k := by
  obtain ⟨h,m,l,g,_⟩ := d
  rw [←minimum h m l g e T k]
  constructor
  · rintro ⟨t,s,f⟩
    refine ⟨t,s,fun i v => ?_⟩
    have a := canonical h (l i v) (Nat.le_max_left B T)
    exact (fixed h (l i v) a s c).mp (f i v _ a)
  rintro ⟨t,s,f⟩
  exact ⟨t,s,fun i v _ a => (fixed h (l i v) a s c).mpr (f i v)⟩

#print axioms allMasks
#print axioms optimum
end KeepTrial
end Envelope
