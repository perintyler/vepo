import Std
import History
namespace Cache
variable {X K D Q A : Type}

/-- Each event is a fresh acquisition result and a selected hit flag.
    A false flag permits bypass, even on a resident key. -/
abbrev Event (X D : Type) := Except D X × Bool

def Hit (pre : List X) : Event X D → Prop
  | (_,false) => True
  | (.error _,true) => False
  | (.ok x,true) => x ∈ pre

def Allowed (pre : List X) (e : Event X D) (post : List X) :=
  ∀ z ∈ post, z ∈ pre ∨ e.1 = .ok z

structure Cap (X : Type) where
  entries : Nat
  bytes : Nat
  weight : X → Nat

def Fits (cap : Cap X) (l : List X) :=
  l.Nodup ∧ l.length ≤ cap.entries ∧ (l.map cap.weight).sum ≤ cap.bytes

inductive Plan (cap : Cap X) : List X → List (Event X D) → Prop
  | stop {pre} : Plan cap pre []
  | step {pre post e rest} : Hit pre e → Allowed pre e post → Fits cap post →
      Plan cap post rest → Plan cap pre (e::rest)

def encode (f : X → K) : Event X D → Event K D
  | (.error d,b) => (.error d,b)
  | (.ok x,b) => (.ok (f x),b)

open Classical in
noncomputable def pack (f : X → K) : List X → List K
  | [] => []
  | x::xs =>
    let ys := pack f xs
    if f x ∈ ys then ys else f x :: ys

variable {f : X → K} {p : List X} {k : K}

theorem mem : k ∈ pack f p ↔ ∃ x ∈ p, f x = k := by
  induction p with
  | nil => simp [pack]
  | cons a l ih =>
    rw [pack]
    simp only [List.mem_cons]
    split
    · rename_i h
      constructor
      · intro m
        obtain ⟨x,hx,e⟩ := ih.mp m
        exact ⟨x,Or.inr hx,e⟩
      · rintro ⟨x,rfl|m,rfl⟩
        · exact h
        · exact ih.mpr ⟨x,m,rfl⟩
    · simp only [List.mem_cons,ih]
      grind

theorem compressed {src : Cap X} {dst : Cap K}
    (size : ∀ x, dst.weight (f x) ≤ src.weight x) (l : List X) :
    (pack f l).Nodup ∧ (pack f l).length ≤ l.length ∧
      ((pack f l).map dst.weight).sum ≤ (l.map src.weight).sum := by
  induction l with
  | nil => simp [pack]
  | cons x xs ih =>
    have h := size x
    simp only [pack]
    split <;> simp only [List.nodup_cons,List.length_cons,List.map_cons,List.sum_cons]
    · exact ⟨ih.1,by omega,by omega⟩
    · exact ⟨⟨by assumption,ih.1⟩,by omega,by omega⟩

theorem simulate {src : Cap X} {dst : Cap K}
    (slots : src.entries ≤ dst.entries) (bytes : src.bytes ≤ dst.bytes)
    (size : ∀ x, dst.weight (f x) ≤ src.weight x)
    {trace : List (Event X D)} (run : Plan src p trace) :
    Plan dst (pack f p) (trace.map (encode f)) := by
  induction run with
  | stop => exact .stop
  | @step pre post e rest hit ok fits _ ih =>
    apply Plan.step _ _ _ ih
    · obtain ⟨r,b⟩ := e
      cases b <;> cases r <;> simp only [Hit,encode] at hit ⊢
      · exact mem.mpr ⟨_,hit,rfl⟩
    · intro j m
      obtain ⟨z,hz,rfl⟩ := mem.mp m
      rcases ok z hz with old|new
      · exact Or.inl (mem.mpr ⟨z,old,rfl⟩)
      · right
        obtain ⟨r,b⟩ := e
        change r = .ok z at new
        subst r; rfl
    · obtain ⟨nd,l,w⟩ := compressed size post
      exact ⟨nd,Nat.le_trans l (Nat.le_trans fits.2.1 slots),
        Nat.le_trans w (Nat.le_trans fits.2.2 bytes)⟩

def value (obs : X → Q → A) (q : Q) : Event X D → Except D A
  | (.error d,_) => .error d
  | (.ok x,_) => .ok (obs x q)

/-- Any resident representative has the same response. No knowledge of
    future requests is used in this local soundness statement. -/
theorem representative (obs : X → Q → A)
    (sound : ∀ a b, f a = f b → Vepo.Agree obs a b)
    {x : X} (hit : f x ∈ pack f p) :
    ∃ y ∈ p, f y = f x ∧ Vepo.Agree obs y x := by
  obtain ⟨y,m,e⟩ := mem.mp hit
  exact ⟨y,m,e,sound y x e⟩

theorem replay (obs : X → Q → A) (dec : K → Q → A)
    (exactness : ∀ x q, dec (f x) q = obs x q)
    (q : Q) (trace : List (Event X D)) :
    (trace.map (encode f)).map (value dec q) = trace.map (value obs q) := by
  induction trace with
  | nil => rfl
  | cons e rest ih =>
    obtain ⟨r,b⟩ := e
    cases r <;> simp [value,encode,exactness,-List.map_map,ih]

#print axioms simulate
#print axioms representative
#print axioms replay
end Cache
