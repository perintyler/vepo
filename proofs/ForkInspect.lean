import ForkRecognition
namespace Envelope
namespace ForkClass
open RankedFork AuditWalk KeepTrial
variable {ids w : Word} {es : Edges} {I : Nat → Prop} {H G : Row} {a b x y c d i B k m n : Nat}

def direct (ids : Word) (es : Edges) (i : Nat) : Bool :=
  ids.all (fun x => decide ((x,i)∈es)) &&
  ids.all (fun x => ids.all (fun y => (es.map Prod.snd).all (fun c =>
    decide ((x≠y ∧ c∉ids ∧ (x,c)∈es ∧ (y,c)∈es) → i≤c))))

theorem one : Walk es x c 1 ↔ (x,c)∈es := by
  constructor
  · intro w
    cases w with
    | step p q => cases p;exact q
  exact fun m => .step .start m

theorem directLaw : direct ids es i=true ↔ Direct (visible ids) (expose ids es) i := by
  simp only [direct,Bool.and_eq_true,List.all_eq_true,decide_eq_true_eq,Direct,visible,expose,one]
  constructor
  · rintro ⟨a,b⟩
    exact ⟨fun x m => ⟨m,a x m⟩,fun x y u v d c h p q =>
      b x u y v c (List.mem_map.mpr ⟨_,p.2,rfl⟩) ⟨d,h,p.2,q.2⟩⟩
  rintro ⟨a,b⟩
  exact ⟨fun x m => (a x m).2,fun x u y v c _ j =>
    b x y u v j.1 c j.2.1 ⟨u,j.2.2.1⟩ ⟨v,j.2.2.2⟩⟩

def separate (ids : Word) (f : Book) : Bool :=
  decide (∀ x∈ids, ∀ y∈ids, x≠y → (table f x y).isSome≠true)

def noMeet (ids : Word) (f : Book) : Bool :=
  decide (∀ x∈ids, ∀ y∈ids, x≠y → ∀ c∈targets ids f,
    (table f x c).isSome=true → (table f y c).isSome≠true)

variable {f : Book}

theorem separateLaw (a : Checked es ids f) :
    separate ids f=true ↔ Apart (visible ids) (expose ids es) := by
  rw [separate,decide_eq_true_eq]
  exact ⟨fun b x y u v d p => b x u y v d (((valid a).1 x u y).mpr p),
    fun b x u y v d p => b x y u v d (((valid a).1 x u y).mp p)⟩

theorem noMeetLaw (a : Checked es ids f) :
    noMeet ids f=true ↔ Disjoint (visible ids) (expose ids es) := by
  rw [noMeet,decide_eq_true_eq]
  constructor
  · intro b x y u v d c p q
    obtain ⟨_,_,w⟩ := p
    exact b x u y v d c (support a u w) (((valid a).1 x u c).mpr ⟨_,u,w⟩)
      (((valid a).1 y v c).mpr q)
  exact fun b x u y v d c _ p q =>
    b x y u v d c (((valid a).1 x u c).mp p) (((valid a).1 y v c).mp q)

#print axioms directLaw
#print axioms separateLaw
#print axioms noMeetLaw
end ForkClass
end Envelope
