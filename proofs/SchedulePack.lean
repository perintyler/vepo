import ScheduleRank
namespace Shared
namespace Schedule
open Profiles.Linear
variable {X S : Type} {fs gs us vs : List (Feature X)} {f g : Feature X} {k : Nat}

abbrev Block (X S : Type) := Feature S × List (Feature X)
variable {a : Feature S} {bs cs : List (Block X S)}

def tensor (a : Feature S) (f : Feature X) : Feature (X × S) := fun z => a z.2*f z.1

def pack (bs : List (Block X S)) := bs.flatMap fun b => b.2.map (tensor b.1)
def masks (bs : List (Block X S)) := bs.map Prod.fst

theorem packStep : pack ((a,fs)::bs)=fs.map (tensor a) ++ pack bs := rfl

theorem expose : @tensor X S=(fun a f z => a z.2*f z.1) := rfl

theorem commute (x y z : Rat) : x*(y*z)=y*(x*z) := by grind

theorem scaleLeft (a : Feature S) (h : Span fs f) : Span (fs.map (tensor a)) (tensor a f) := by
  induction h with
  | zero => simp [expose,Rat.mul_zero];exact .zero
  | feature m => exact .feature (List.mem_map_of_mem m)
  | add _ _ p q =>
    simpa only [expose,Rat.mul_add] using Span.add p q
  | scale c _ p =>
    simpa only [expose,commute (a _)] using Span.scale c p

theorem scaleRight {vs : List (Feature S)} (g : Feature X) (h : Span vs a) :
    Span (vs.map (fun c => tensor c g)) (tensor a g) := by
  induction h with
  | zero => simp [expose,Rat.zero_mul];exact .zero
  | feature m => exact .feature (List.mem_map_of_mem m)
  | add _ _ p q => simpa only [expose,Rat.add_mul] using Span.add p q
  | scale c _ p => simpa only [expose,Rat.mul_assoc] using Span.scale c p

theorem liftSpan (a : Feature S) (h : covers fs gs) :
    covers (fs.map (tensor a)) (gs.map (tensor a)) := by
  intro g m
  obtain ⟨f,n,rfl⟩ := List.mem_map.mp m
  exact scaleLeft a (h _ n)

theorem sectionSpan {u : Feature (X × S)} (h : Span (pack bs) u) (x : X) :
    Span (masks bs) (fun s => u (x,s)) := by
  induction h with
  | zero => exact .zero
  | feature m =>
    obtain ⟨⟨a,fs⟩,l,n⟩ := List.mem_flatMap.mp m
    obtain ⟨f,_,rfl⟩ := List.mem_map.mp n
    simpa only [expose,Rat.mul_comm (f x)] using
      Span.scale (f x) (Span.feature (fs:=masks bs) (f:=a) (List.mem_map.mpr ⟨_,l,rfl⟩))
  | add _ _ p q => exact .add p q
  | scale c _ p => exact .scale c p

theorem collapse (h : Span (pack bs) (tensor a f)) (w : ¬Span (masks bs) a) :
    f=(fun _ => 0) := by
  funext x
  apply Classical.byContradiction
  intro g
  have e : (fun s => (f x)⁻¹*tensor a f (x,s))=a := by
    funext s
    simp only [tensor,Rat.mul_comm (a s),← Rat.mul_assoc,Rat.inv_mul_cancel _ g,Rat.one_mul]
  exact w (e ▸ Span.scale (f x)⁻¹ (sectionSpan h x))

#print axioms collapse
end Schedule
end Shared
