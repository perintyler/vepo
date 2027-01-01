import RecordTable
namespace CutModel
namespace Alignment
open Records

def inside (v : Int) := -1≤v ∧ v≤3
def allowed (g h d : Int) := inside g ∧ inside h ∧ inside (g+d) ∧ inside (h+d) ∧
  -3≤d ∧ d≤1 ∧ g-h≤3 ∧ h-g≤3

def profile (t : Word) (g h d : Int) :=
  let s : Int := score t (text false false)
  score t (text false true)=(s+g : Int) ∧ score t (text true false)=(s+h : Int) ∧
    score t (text true true)=(s+g+h+d : Int)

theorem flank (t l r : Word) (c : Letter) (p : Word) (n : p.length=3) :
    inside ((score t (l++(p++r)) : Int)-score t (l++([c]++r))) := by
  have a := replace t l p [c] r
  have b := replace t l [c] p r
  simp only [List.length_cons,List.length_nil] at b
  unfold inside
  omega

theorem common (t : Word) :
    score t (text false true)≤score t (text true false)+3 ∧
    score t (text true false)≤score t (text false true)+3 := by
  have c := cap t [some 0,some 4,some 3] [none,none]
  have i := fit t [some 0,some 4,some 3]
  have e := cap t [some 2] [none,none,some 4,some 1]
  have j := fit t [some 2]
  have f := cap t [none,none] [some 4,some 1]
  change score t [none,none,some 4,some 1]≤_ at f
  have k := fit t [some 4,some 1]
  have x := more t (by decide : List.Sublist [none,none] (text false true))
  have y := more t (by decide : List.Sublist [none,none] (text true false))
  change score t (text false true)≤_ at c
  change score t (text true false)≤_ at e
  simp only [List.length_cons,List.length_nil] at i j k
  omega

theorem bounds (t : Word) (g h d : Int) (e : profile t g h d) : allowed g h d := by
  have i : inside ((score t (text false true) : Int)-score t (text false false)) :=
    flank t [some 0,some 4] [] (some 1) [some 3,none,none] rfl
  have j : inside ((score t (text true false) : Int)-score t (text false false)) :=
    flank t [] [some 4,some 1] (some 0) [some 2,none,none] rfl
  have k : inside ((score t (text true true) : Int)-score t (text true false)) :=
    flank t [some 2,none,none,some 4] [] (some 1) [some 3,none,none] rfl
  have m : inside ((score t (text true true) : Int)-score t (text false true)) :=
    flank t [] [some 4,some 3,none,none] (some 0) [some 2,none,none] rfl
  have p : -2≤standard t ∧ standard t≤6 := by
    have := (image (standard t)).mp ⟨t,rfl⟩
    unfold possible at this
    omega
  have z : standard t=2*((score t (text false true) : Int)+score t (text true false)-
    score t (text false false)-score t (text true true)) := equation t [some 4] [some 0] [some 1] [some 2,none,none] [some 3,none,none]
  have := common t
  simp only [allowed,profile,inside] at *
  omega

#print axioms bounds
end Alignment
end CutModel
