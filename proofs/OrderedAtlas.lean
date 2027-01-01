import Readout
import LayeredWords
import AtlasTrace
namespace Siblings
variable {V E I A O X : Type}

open Trace

def leaves : Observer I A Bool O → List (List Bool)
  | .done _ => [[]]
  | .ask _ _ k => ((leaves (k false)).map (false :: ·)) ++
      ((leaves (k true)).map (true :: ·))

theorem listed (x : Input I A) (m : Observer I A Bool O) : log x m ∈ leaves m := by
  induction m with
  | done => simp [leaves,log]
  | ask i f k ih =>
    rw [leaves,log]
    cases e : f (x i)
    · exact List.mem_append_left _ (List.mem_map.mpr ⟨_,ih false,rfl⟩)
    · exact List.mem_append_right _ (List.mem_map.mpr ⟨_,ih true,rfl⟩)

theorem representatives (key : X → List Bool) (ks : List (List Bool)) :
    ∃ xs : List X, xs.length≤ks.length ∧ ∀ x, key x∈ks → ∃ y∈xs, key x=key y := by
  classical
  induction ks with
  | nil => exact ⟨[],by simp⟩
  | cons k ks ih =>
    obtain ⟨xs,b,d⟩ := ih
    by_cases e : ∃ y, key y=k
    · obtain ⟨y,rfl⟩ := e
      refine ⟨y::xs,by simpa using b,fun x l => ?_⟩
      rcases List.mem_cons.mp l with u|u
      · exact ⟨_,by simp,u⟩
      · obtain ⟨z,p,q⟩ := d x u
        exact ⟨_,List.mem_cons_of_mem _ p,q⟩
    · exact ⟨xs,by simp; omega,fun x l =>
        d _ ((List.mem_cons.mp l).resolve_left (fun v => e ⟨x,v⟩))⟩

variable {g : Graph V E} {s t : V} {paint : Paint E I A} {word : X → Input I A}

theorem discover (h : Model g s t paint (fun _ => True) word) (m : Observer I A Bool O)
    (seed : X) (fuel : Nat) (b : (leaves m).length≤fuel) (z : X) :
    let alg := explore (decode (O:=O) g s t paint word) seed fuel
    let src := report word m
    let key := keyOf word m
    ((reads src alg).map key).count (key z)=1 ∧
    (notes (word z) m,output (word z) m)∈log src alg := by
  intro alg src key
  obtain ⟨xs,d,e⟩ := representatives key (leaves m)
  have c : Cover key xs := fun x => e x (listed _ _)
  have r : Rigid key := fun x y => rigid (word x) (word y) m
  have w := once r (honest h m) c seed fuel (Nat.le_trans d b) z
  refine ⟨w,?_⟩
  have mem := List.count_pos_iff.mp (Nat.lt_of_lt_of_eq (by decide : 0<1) w.symm)
  obtain ⟨y,u,l⟩ := List.mem_map.mp mem
  have p (x y : Input I A) (o : Observer I A Bool O) (v : log x o=log y o) :
      notes x o=notes y o := by
    induction o with
    | done => rfl
    | ask i f k ih =>
      obtain ⟨l,d⟩ := List.cons.inj v
      rw [← l] at d
      simp only [notes,← l,ih _ d]
  unfold alg explore
  rw [book]
  exact List.mem_map.mpr ⟨y,u,Prod.ext (p _ _ _ l) (verdict l)⟩

def labeled (word : X → Input I A) (m : Observer I A Bool O)
    (f : List Bool → Bool) (x : X) := (notes (word x) m,f (keyOf word m x))

theorem labelCost {R B : Type} (m : Observer I A Bool O)
    (alg : Observer X (Notes I A × Bool) R B) (answer : B → X → Bool)
    (a : Atlas.Recovers (keyOf word m) (labeled word m) alg answer)
    (f : List Bool → Bool) {ks : List (List Bool)} (d : ks.Nodup)
    (u : ∀ t∈ks, ∃ x, keyOf word m x=t) :
    ks.length≤(reads (labeled word m f) alg).length :=
  Atlas.lower (fun _ _ _ e => Prod.ext rfl e) a f d u

#print axioms labelCost
namespace Menu
theorem allChoices {T : Type} (M : Menu T A) (m n : Nat)
    (o : Observer (Fin n) A Bool O) (seed z : Choice M m n)
    (fuel : Nat) (b : (leaves o).length≤fuel) :
    let alg := explore (decode (O:=O) (graph M) (0,0) (m,n) (Siblings.Menu.paint n) Siblings.Menu.word) seed fuel
    let src := report (Siblings.Menu.word (M:=M) (m:=m)) o
    let key := keyOf (Siblings.Menu.word (M:=M) (m:=m)) o
    ((reads src alg).map key).count (key z)=1 ∧
    (notes (Siblings.Menu.word z) o,output (Siblings.Menu.word z) o)∈log src alg :=
  discover (model M m n) o seed fuel b z
#print axioms allChoices
end Menu
end Siblings
