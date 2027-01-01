import RecordEight
namespace CutModel
namespace Alignment
open Records

theorem cell00 (d : Int) (e : allowed (-1) (-1) d) :
    ∃ t, t.length≤8 ∧ profile t (-1) (-1) d := by
  have c : d=0 ∨ d=1 := by
    simp only [allowed,inside] at e
    omega
  rcases c with rfl|rfl
  · refine ⟨[some 0,some 1],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide
  · refine ⟨[some 0,some 1,some 2],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide

theorem cell01 (d : Int) (e : allowed (-1) 0 d) :
    ∃ t, t.length≤8 ∧ profile t (-1) 0 d := by
  have c : d=0 ∨ d=1 := by
    simp only [allowed,inside] at e
    omega
  rcases c with rfl|rfl
  · refine ⟨[some 1],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide
  · refine ⟨[some 1,some 2],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide

theorem cell02 (d : Int) (e : allowed (-1) 1 d) :
    ∃ t, t.length≤8 ∧ profile t (-1) 1 d := by
  have c : d=0 ∨ d=1 := by
    simp only [allowed,inside] at e
    omega
  rcases c with rfl|rfl
  · refine ⟨[some 2,some 1],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide
  · refine ⟨[some 2,none,some 3,some 0,some 1],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide

theorem cell03 (d : Int) (e : allowed (-1) 2 d) :
    ∃ t, t.length≤8 ∧ profile t (-1) 2 d := by
  have c : d=0 ∨ d=1 := by
    simp only [allowed,inside] at e
    omega
  rcases c with rfl|rfl
  · refine ⟨[some 2,none,some 4,some 1],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide
  · refine ⟨[some 2,none,none,some 3,some 0,none,some 4,some 1],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide

theorem cell10 (d : Int) (e : allowed 0 (-1) d) :
    ∃ t, t.length≤8 ∧ profile t 0 (-1) d := by
  have c : d=0 ∨ d=1 := by
    simp only [allowed,inside] at e
    omega
  rcases c with rfl|rfl
  · refine ⟨[some 0],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide
  · refine ⟨[some 3,some 0],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide

theorem cell11 (d : Int) (e : allowed 0 0 d) :
    ∃ t, t.length≤8 ∧ profile t 0 0 d := by
  have c : d=(-1) ∨ d=0 ∨ d=1 := by
    simp only [allowed,inside] at e
    omega
  rcases c with rfl|rfl|rfl
  · refine ⟨[some 1,some 0],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide
  · refine ⟨[],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide
  · refine ⟨[some 1,some 2,some 3],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide

theorem cell12 (d : Int) (e : allowed 0 1 d) :
    ∃ t, t.length≤8 ∧ profile t 0 1 d := by
  have c : d=(-1) ∨ d=0 ∨ d=1 := by
    simp only [allowed,inside] at e
    omega
  rcases c with rfl|rfl|rfl
  · refine ⟨[none,some 1],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide
  · refine ⟨[some 2],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide
  · refine ⟨[some 1,some 2,none,some 3],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide

theorem cell13 (d : Int) (e : allowed 0 2 d) :
    ∃ t, t.length≤8 ∧ profile t 0 2 d := by
  have c : d=(-1) ∨ d=0 ∨ d=1 := by
    simp only [allowed,inside] at e
    omega
  rcases c with rfl|rfl|rfl
  · refine ⟨[some 2,none,some 1],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide
  · refine ⟨[some 2,none,some 4],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide
  · refine ⟨[some 2,none,some 4,some 1,none,some 4,some 3],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide

theorem cell14 (d : Int) (e : allowed 0 3 d) :
    ∃ t, t.length≤8 ∧ profile t 0 3 d := by
  have c : d=(-1) ∨ d=0 := by
    simp only [allowed,inside] at e
    omega
  rcases c with rfl|rfl
  · refine ⟨[some 2,none,none,some 4,some 1],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide
  · refine ⟨[some 2,none,none,some 4,some 1,some 3],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide

theorem cell20 (d : Int) (e : allowed 1 (-1) d) :
    ∃ t, t.length≤8 ∧ profile t 1 (-1) d := by
  have c : d=0 ∨ d=1 := by
    simp only [allowed,inside] at e
    omega
  rcases c with rfl|rfl
  · refine ⟨[some 0,some 3],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide
  · refine ⟨[some 4,some 0,some 3,some 4,none],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide

theorem cell21 (d : Int) (e : allowed 1 0 d) :
    ∃ t, t.length≤8 ∧ profile t 1 0 d := by
  have c : d=(-1) ∨ d=0 ∨ d=1 := by
    simp only [allowed,inside] at e
    omega
  rcases c with rfl|rfl|rfl
  · refine ⟨[some 0,none],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide
  · refine ⟨[some 3],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide
  · refine ⟨[some 0,some 1,none,none,some 3,none],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide

theorem cell22 (d : Int) (e : allowed 1 1 d) :
    ∃ t, t.length≤8 ∧ profile t 1 1 d := by
  have c : d=(-2) ∨ d=(-1) ∨ d=0 ∨ d=1 := by
    simp only [allowed,inside] at e
    omega
  rcases c with rfl|rfl|rfl|rfl
  · refine ⟨[some 0,none,none,some 1],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide
  · refine ⟨[none],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide
  · refine ⟨[some 2,some 3],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide
  · refine ⟨[some 1,none,none,some 3,none],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide

theorem cell23 (d : Int) (e : allowed 1 2 d) :
    ∃ t, t.length≤8 ∧ profile t 1 2 d := by
  have c : d=(-2) ∨ d=(-1) ∨ d=0 ∨ d=1 := by
    simp only [allowed,inside] at e
    omega
  rcases c with rfl|rfl|rfl|rfl
  · refine ⟨[none,none,some 1],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide
  · refine ⟨[some 2,none],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide
  · refine ⟨[some 2,none,some 3],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide
  · refine ⟨[some 1,some 2,none,none,some 3,none],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide

theorem cell24 (d : Int) (e : allowed 1 3 d) :
    ∃ t, t.length≤8 ∧ profile t 1 3 d := by
  have c : d=(-2) ∨ d=(-1) ∨ d=0 := by
    simp only [allowed,inside] at e
    omega
  rcases c with rfl|rfl|rfl
  · refine ⟨[some 2,none,none,some 1],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide
  · refine ⟨[some 2,none,none,some 4],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide
  · refine ⟨[some 2,none,none,some 4,some 3],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide

theorem cell30 (d : Int) (e : allowed 2 (-1) d) :
    ∃ t, t.length≤8 ∧ profile t 2 (-1) d := by
  have c : d=0 ∨ d=1 := by
    simp only [allowed,inside] at e
    omega
  rcases c with rfl|rfl
  · refine ⟨[some 0,some 4,some 3,none],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide
  · refine ⟨[some 0,some 4,some 1,none,some 4,some 3,none,none],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide

theorem cell31 (d : Int) (e : allowed 2 0 d) :
    ∃ t, t.length≤8 ∧ profile t 2 0 d := by
  have c : d=(-1) ∨ d=0 ∨ d=1 := by
    simp only [allowed,inside] at e
    omega
  rcases c with rfl|rfl|rfl
  · refine ⟨[some 0,some 3,none],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide
  · refine ⟨[some 4,some 3,none],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide
  · refine ⟨[some 0,some 1,none,none,some 3,none,none],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide

theorem cell32 (d : Int) (e : allowed 2 1 d) :
    ∃ t, t.length≤8 ∧ profile t 2 1 d := by
  have c : d=(-2) ∨ d=(-1) ∨ d=0 ∨ d=1 := by
    simp only [allowed,inside] at e
    omega
  rcases c with rfl|rfl|rfl|rfl
  · refine ⟨[some 0,none,none],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide
  · refine ⟨[some 3,none],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide
  · refine ⟨[some 2,some 4,some 3,none],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide
  · refine ⟨[some 1,none,none,some 3,none,none],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide

theorem cell33 (d : Int) (e : allowed 2 2 d) :
    ∃ t, t.length≤8 ∧ profile t 2 2 d := by
  have c : d=(-3) ∨ d=(-2) ∨ d=(-1) ∨ d=0 ∨ d=1 := by
    simp only [allowed,inside] at e
    omega
  rcases c with rfl|rfl|rfl|rfl|rfl
  · refine ⟨[some 0,some 3,some 2,none,none,some 1],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide
  · refine ⟨[none,none],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide
  · refine ⟨[some 2,some 3,none],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide
  · refine ⟨[none,none,some 3,none],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide
  · refine ⟨[some 1,some 2,none,none,some 3,none,none],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide

theorem cell34 (d : Int) (e : allowed 2 3 d) :
    ∃ t, t.length≤8 ∧ profile t 2 3 d := by
  have c : d=(-3) ∨ d=(-2) ∨ d=(-1) ∨ d=0 := by
    simp only [allowed,inside] at e
    omega
  rcases c with rfl|rfl|rfl|rfl
  · refine ⟨[some 3,some 2,none,none,some 1],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide
  · refine ⟨[some 2,none,none],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide
  · refine ⟨[some 2,none,some 3,none],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide
  · refine ⟨[some 2,none,none,some 3,none],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide

theorem cell41 (d : Int) (e : allowed 3 0 d) :
    ∃ t, t.length≤8 ∧ profile t 3 0 d := by
  have c : d=(-1) ∨ d=0 := by
    simp only [allowed,inside] at e
    omega
  rcases c with rfl|rfl
  · refine ⟨[some 0,some 4,some 3,none,none],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide
  · refine ⟨[some 0,none,some 4,some 3,none,none],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide

theorem cell42 (d : Int) (e : allowed 3 1 d) :
    ∃ t, t.length≤8 ∧ profile t 3 1 d := by
  have c : d=(-2) ∨ d=(-1) ∨ d=0 := by
    simp only [allowed,inside] at e
    omega
  rcases c with rfl|rfl|rfl
  · refine ⟨[some 0,some 3,none,none],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide
  · refine ⟨[some 4,some 3,none,none],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide
  · refine ⟨[none,some 4,some 3,none,none],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide

theorem cell43 (d : Int) (e : allowed 3 2 d) :
    ∃ t, t.length≤8 ∧ profile t 3 2 d := by
  have c : d=(-3) ∨ d=(-2) ∨ d=(-1) ∨ d=0 := by
    simp only [allowed,inside] at e
    omega
  rcases c with rfl|rfl|rfl|rfl
  · refine ⟨[some 0,some 3,some 2,none,none],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide
  · refine ⟨[some 3,none,none],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide
  · refine ⟨[none,some 3,none,none],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide
  · refine ⟨[none,none,some 3,none,none],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide

theorem cell44 (d : Int) (e : allowed 3 3 d) :
    ∃ t, t.length≤8 ∧ profile t 3 3 d := by
  have c : d=(-3) ∨ d=(-2) ∨ d=(-1) ∨ d=0 := by
    simp only [allowed,inside] at e
    omega
  rcases c with rfl|rfl|rfl|rfl
  · refine ⟨[some 3,some 2,none,none],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide
  · refine ⟨[some 2,some 3,none,none],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide
  · refine ⟨[some 2,none,some 3,none,none],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide
  · refine ⟨[some 2,none,none,some 3,none,none],by decide,?_⟩
    simp only [profile,← fastLaw]
    decide

end Alignment
end CutModel
