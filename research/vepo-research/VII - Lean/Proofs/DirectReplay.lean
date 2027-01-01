import DirectTag
namespace Envelope
namespace DirectSum
open Transcript
variable {X D α β : Type} {m k : Nat} {x y : X}

abbrev Events (D X : Type) := List (Except D X)
variable {es : Events D X}

noncomputable def ids (es : Events D X) := Cache.pack id (es.filterMap Except.toOption)

theorem distinct (es : Events D X) : (ids es).Nodup := by
  let c : Cache.Cap X := ⟨0,0,fun _ => 0⟩
  exact (Cache.compressed (src:=c) (dst:=c) (f:=id)
    (fun _ => Nat.le_refl _) (es.filterMap Except.toOption)).1

theorem mem : x ∈ ids es ↔ Except.ok x ∈ es := by
  rw [ids,Cache.mem]
  constructor
  · rintro ⟨y,v,rfl⟩
    obtain ⟨t,h,f⟩ := List.mem_filterMap.mp v
    cases t <;> simp [Except.toOption] at f
    subst y
    exact h
  exact fun z => ⟨x,List.mem_filterMap.mpr ⟨.ok x,z,rfl⟩,rfl⟩

def emit (g : X → α) : Except D X → Except D α
  | .error d => .error d
  | .ok x => .ok (g x)

def replay (es : Events D X) (g : X → α) := es.map (emit g)

theorem agree {g h : X → α} :
    replay es g = replay es h ↔ ∀ x ∈ ids es, g x=h x := by
  rw [replay,replay,List.map_inj_left]
  constructor
  · intro p x z
    exact Except.ok.inj (p (.ok x) (mem.mp z))
  rintro p (d|x) r
  · rfl
  exact congrArg Except.ok (p x (mem.mpr r))

def output (es : Events D X) (F : X → Nat → α) (world : X → Nat) :=
  replay es (fun x => F x (world x))

theorem sameActive {F : Nat → α} {G : Nat → β}
    (e : ∀ i, F i = F 0 ↔ G i = G 0) :
    Target.active m F = Target.active m G := by
  unfold Target.active
  apply List.filter_congr
  intro i _
  apply Bool.eq_iff_iff.mpr
  simp only [decide_eq_true_eq,Ne,e]

variable [DecidableEq X]

theorem effect (F : X → Nat → α) (h : x ∈ ids es) :
    Target.active m (fun a => output es F (solo x a)) = Target.active m (F x) := by
  apply sameActive
  intro i
  rw [output,output,agree]
  constructor
  · exact fun f => by simpa [solo] using f _ h
  intro f y _
  unfold solo
  split <;> grind

#print axioms effect
end DirectSum
end Envelope
