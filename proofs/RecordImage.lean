import RecordCatalogue
namespace CutModel
namespace Alignment
open Records

theorem short (g h d : Int) (e : allowed g h d) :
    ∃ t, t.length≤8 ∧ profile t g h d := by
  have z (x : Int) (a : inside x) : x=(-1) ∨ x=0 ∨ x=1 ∨ x=2 ∨ x=3 := by
    unfold inside at a
    omega
  have x := z g e.1
  have y := z h e.2.1
  rcases x with rfl|rfl|rfl|rfl|rfl <;> rcases y with rfl|rfl|rfl|rfl|rfl
  · exact cell00 d e
  · exact cell01 d e
  · exact cell02 d e
  · exact cell03 d e
  · simp only [allowed] at e;omega
  · exact cell10 d e
  · exact cell11 d e
  · exact cell12 d e
  · exact cell13 d e
  · exact cell14 d e
  · exact cell20 d e
  · exact cell21 d e
  · exact cell22 d e
  · exact cell23 d e
  · exact cell24 d e
  · exact cell30 d e
  · exact cell31 d e
  · exact cell32 d e
  · exact cell33 d e
  · exact cell34 d e
  · simp only [allowed] at e;omega
  · exact cell41 d e
  · exact cell42 d e
  · exact cell43 d e
  · exact cell44 d e

theorem characterize (g h d : Int) :
    (∃ t, profile t g h d) ↔ allowed g h d := by
  constructor
  · rintro ⟨t,e⟩
    exact bounds _ _ _ _ e
  intro e
  obtain ⟨t,_,w⟩ := short g h d e
  exact ⟨t,w⟩

theorem threshold (n : Nat) :
    (∀ g h d, allowed g h d → ∃ t, t.length≤n ∧ profile t g h d) ↔ 8≤n := by
  constructor
  · intro e
    obtain ⟨t,u,v⟩ := e 2 (-1) 1 (by unfold allowed inside;decide)
    exact Nat.le_trans (eight t v) u
  intro h g k d e
  obtain ⟨t,u,v⟩ := short g k d e
  exact ⟨t,Nat.le_trans u h,v⟩

def vals : List Int := [-1,0,1,2,3]
def diffs : List Int := [-3,-2,-1,0,1]
def codes : List (Int × Int × Int) :=
  vals.flatMap fun g => vals.flatMap fun h =>
    (diffs.filter fun d => decide (-1≤g+d ∧ g+d≤3 ∧ -1≤h+d ∧ h+d≤3 ∧
      g-h≤3 ∧ h-g≤3)).map fun d => (g,h,d)

theorem member (g h d : Int) : (g,h,d)∈codes ↔ ∃ t, profile t g h d := by
  rw [characterize]
  simp only [codes,List.mem_flatMap,List.mem_map,List.mem_filter,decide_eq_true_eq,
    Prod.mk.injEq]
  constructor
  · rintro ⟨a,i,b,j,c,⟨k,u⟩,rfl,rfl,rfl⟩
    simp [vals,diffs] at i j k
    unfold allowed inside
    omega
  intro e
  refine ⟨g,?_,h,?_,d,⟨?_,?_⟩,rfl,rfl,rfl⟩ <;>
    simp [vals,diffs,allowed,inside] at * <;> omega

theorem count : codes.Nodup ∧ codes.length=68 := by decide

#print axioms count
#print axioms member
#print axioms threshold
end Alignment
end CutModel
