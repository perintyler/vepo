import CopyGenerate
namespace CutModel
namespace Transport
open Allocation Records Copies

theorem supported (vs : List Nat) (es : List Lot) (v : Volume) (h : domain vs es)
    (p : plan es v) : ∀ i, i∉vs → v i=0 := by
  induction es generalizing v with
  | nil => exact fun i _ => p i
  | cons e es ih =>
    obtain ⟨x,y,_,r⟩ := p
    intro i m
    have z := (h e (by simp)).2
    have a : i≠e.i := by rintro rfl;exact m z.1
    have b : i≠e.j := by rintro rfl;exact m z.2
    simpa [pay,amount,a,b] using ih _ (fun _ g => h _ (by simp [g])) r i m

def synthesize (vs : List Nat) (es : List Lot) (v : Volume) :=
  let w := correct vs es v
  (w,generate vs es w)

theorem synthesis (vs : List Nat) (es : List Lot) (v : Volume) (a : vs.Nodup)
    (h : domain vs es) (c : ∀ i, i∉vs → v i=0) :
    let z := synthesize vs es v
    documents es z.1 z.2 ∧ compact z.2 ∧ distance vs v z.1=deficit vs es v ∧
      ∀ w bs, documents es w bs → distance vs v z.1≤distance vs v w := by
  obtain ⟨⟨bs,b,_⟩,m,d⟩ := optimal vs es v a h c
  have p := Allocation.decode _ _ _ b
  obtain ⟨f,g⟩ := generateLaw vs es _ a h (supported _ _ _ h p) p
  exact ⟨f,g,m,d⟩

def objective (x : Bits) : List Lot → List (List Word) → Int
  | e::es,ts::us => bill ts (x e.j) (x e.i)+objective x es us
  | _,_ => 0

def coupling (x : Bits) : List Lot → Int
  | [] => 0
  | e::es => part (x e.i && x e.j) e.w+coupling x es

theorem localPrice (ts : List Word) (x y w : Int) (p : Copies.total ts=vector x y w)
    (b a : Bool) :
    bill ts b a=bill ts false false+2*(part a x+part b y-part (a && b) w) := by
  rw [normalized] at p
  simp only [relative,vector,Prod.mk.injEq] at p
  cases b <;> cases a <;> simp [part] <;> omega

#print axioms synthesis
end Transport
end CutModel
