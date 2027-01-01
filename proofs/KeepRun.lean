import KeepPacket
namespace Envelope
namespace KeepTrial
open RankedFork AuditWalk Leaves ForkPlan EmitGraph Transcript
variable {ids xs : Word} {es ds gs : Edges} {a b i j x y c n m B d k e T U : Nat}

structure Ready (ids : Word) (B i T : Nat) (es : Edges) : Prop where
  high : B≤T
  bound : Bound (visible ids) (expose ids es) T
  alone : Isolated es T
  same : Pure (visible ids) (expose ids es) (row (visible ids) B i)

theorem advance (a : Ready ids B i T es) (b : Between T (T+7) gs) :
    Ready ids B i (T+7) (es++gs) := by
  refine ⟨Nat.le_trans a.high (by omega),?_,retain a.alone (by omega) b,?_⟩
  · rw [future a.bound b]
    exact Attached.raiseBound a.bound (by omega)
  rw [future a.bound b]
  exact a.same

abbrev Store := Edges → Packet → Option Bool → Edges

def Good (ids : Word) (B : Nat) (f : Store) :=
  ∀ es r T z, ForkPlan.Valid ids B r → Between T (T+7) (f es (emit r T) z)

def commit : Store := fun _ p _ => edges p
def lostOnly : Store := fun _ p z => if z.isNone then edges p else []

theorem commitGood : Good ids B commit := fun _ _ _ _ v => packetBlock v

theorem lostGood : Good ids B lostOnly := by
  intro es r T z v
  cases z
  · exact packetBlock v
  simp [Between,lostOnly]

def accumulate (store : Store) : PlanTree → Edges → List Bool → (Nat × Log) × Edges
  | .stop x,es,_ => ((x,[]),es)
  | .ask p next,es,mask =>
    let z := if mask.headD false then none else some (observe es p)
    let ((label,log),out) := accumulate store (next z) (es++store es p z) mask.tail
    ((label,(p,z)::log),out)

variable {store : Store} {mask : List Bool} {t : PlanTree}

theorem trace (h : Below (visible ids) B) (w : World (visible ids) B i)
    (a : Ready ids B i T es) (s : Safe ids B T t) (c : Good ids B store) :
    let out := accumulate store t es mask
    out.1=simulate (reply ids B i) t mask ∧
    expose ids out.2=expose ids es ∧ Ready ids B i (T+7*out.1.2.length) out.2 := by
  induction t generalizing T es mask with
  | stop => exact ⟨rfl,rfl,by simpa [accumulate]⟩
  | ask p next ih =>
    obtain ⟨⟨r,v,rfl⟩,q⟩ := s
    have u : Compatible es r T := by
      intro x m y l
      exact ((Nat.not_le_of_gt (a.alone x y l)) ((range h v a.high).1 x m)).elim
    have eq := transfer h a.high v a.bound u a.same w
    let p := emit r T
    let z := if mask.headD false then none else some (reply ids B i p)
    have b := c es r T z v
    obtain ⟨g,j,l⟩ := ih z (mask:=mask.tail) (advance a b) (q z)
    dsimp only
    rw [accumulate,simulate,eq]
    refine ⟨?_,j.trans (future a.bound b),?_⟩
    · exact congrArg (fun x : Nat × Log => (x.1,(p,z)::x.2)) g
    simp only [List.length_cons,Nat.mul_add,Nat.mul_one]
    rw [Nat.add_comm (7*_) 7,←Nat.add_assoc]
    exact l

#print axioms advance
#print axioms trace
end KeepTrial
end Envelope
