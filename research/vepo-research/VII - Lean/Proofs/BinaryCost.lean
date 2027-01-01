import BinaryClauses
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

namespace Alternating
variable {h m k : Nat}

def flip (l : Lit) : Lit := (l.1,!l.2)

def complement (cs : Formula) := cs.flatten.map flip
def file (cs : Formula) (us : Clause) := board (complement cs++us) cs
def bias (cs : Formula) : Int := (cs.flatten.length : Int)-cs.length

theorem satFlip (x : Bits) (l : Lit) : sat x l+sat x (flip l)=1 := by
  obtain ⟨i,b⟩ := l
  cases b <;> cases h : x i <;> simp [sat,flip,h]

theorem addCount (x : Bits) (ls us : Clause) :
    count x (ls++us)=count x ls+count x us := by simp [count]

theorem totalCount (x : Bits) (ls : Clause) :
    count x ls+count x (ls.map flip)=ls.length := by
  induction ls with
  | nil => rfl
  | cons l ls ih =>
    have e := satFlip x l
    simp only [count,List.map_cons,List.sum_cons,List.length_cons] at ih ⊢
    omega

theorem mass (x : Bits) (cs : Formula) :
    (runs x cs).sum=count x cs.flatten := by
  induction cs with
  | nil => rfl
  | cons c cs ih =>
    rw [List.flatten_cons,addCount,← ih]
    rfl

theorem balances (x : Bits) (cs : Formula) :
    positives (runs x cs)+loss x cs=cs.length := by
  induction cs with
  | nil => rfl
  | cons c cs ih =>
    simp only [positives,runs,loss,List.map_cons,List.sum_cons,List.length_cons,bonus] at ih ⊢
    split <;> omega

theorem targetLength (m : Nat) : (target m).length=2*m := by
  induction m with
  | zero => rfl
  | succ m ih =>
    rw [target,List.length_cons,List.length_cons,ih]
    omega

theorem sourceLength (z : Nat) (ks : List Nat) :
    (source z ks).length=z+ks.sum+ks.length := by
  induction ks with
  | nil => simp [source,runA]
  | cons k ks ih =>
    simp only [source,segment,runA,List.length_append,List.length_replicate,
      List.length_cons,List.sum_cons,ih]
    omega

theorem fixed (x : Bits) (cs : Formula) (us : Clause) :
    (render (file cs us) x).length=cs.flatten.length+cs.length+count x us := by
  rw [file,layout,sourceLength,addCount,mass,complement]
  have h := totalCount x cs.flatten
  rw [runs,List.length_map]
  omega

theorem charge (x : Bits) (cs : Formula) (us : Clause) :
    energy (target cs.length) (file cs us) x=bias cs+2*loss x cs+count x us := by
  have h : score (render (file cs us) x) (target cs.length)=
      cs.length+positives (runs x cs) := by
    rw [file,layout]
    have e := alternating (runs x cs) (count x (complement cs++us))
    simpa only [runs,List.length_map] using e
  have g := balances x cs
  rw [energy,value,h,fixed,targetLength,bias]
  omega

#print axioms fixed
#print axioms charge
end Alternating
end Residual
end Alignment
end CutModel
