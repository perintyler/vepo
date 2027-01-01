import PatternLaw
namespace Occupancy
namespace Posterior
open Hall Hall.Seed Hall.Seed.Anonymous Batch Marginal Marginal.Stop Marginal.Stop.Many
open scoped Classical
variable {I X Y Z K : Type} {is js : List I} {obs : I → List X} {key : X → K}
variable {accept : I → Y → Prop} {choices : List Y} {n : Nat} {f g : Int}

def cases := [false,true]
def flip (i : Bool) := if i then [true,true,true,false] else [false,false,false,true]
def correct (i y : Bool) := y=i

theorem sees : fits cases flip correct 1 1 4 := by
  refine ⟨Unit,[()],fun l _ => l.headD false,by decide,?_⟩
  intro i _
  cases i <;> simp [failures,draws,flip,correct,error,add,volume]

theorem blind : ¬limited cases flip correct 1 1 4 := by
  rintro ⟨Z,l,u,p,h⟩
  have one (z : Z) :
      add (draws (flip false) 1)
        (fun x => error (correct false) (u (pattern cases (Powers.words flip 1) x) z))+
      add (draws (flip true) 1)
        (fun x => error (correct true) (u (pattern cases (Powers.words flip 1) x) z))=4 := by
    cases e : u [false,true] z <;>
      simp [pattern,cases,Powers.words,draws,flip,add,error,correct,e]
  have both : failures (flip false) 1 l (u ∘ pattern cases (Powers.words flip 1)) (correct false)+
      failures (flip true) 1 l (u ∘ pattern cases (Powers.words flip 1)) (correct true)=
      l.length*4 := by
    rw [failures,failures,← addBoth,← constant l 4]
    exact addExt (fun z _ => one z)
  have a := h false (by decide)
  have b := h true (by decide)
  have e (i : Bool) : volume (flip i) l 1=l.length*4 := by cases i <;> simp [volume,flip]
  rw [e] at a b
  omega

#print axioms sees
#print axioms blind
end Posterior
end Occupancy
