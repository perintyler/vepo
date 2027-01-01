import ReplayArm
namespace Envelope
namespace HistoryReplay
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps

open CoverDAG
variable {o : Origin}

def freshIDs (o : Origin) (v : Word) :=
  spare o.original o.selected (startAt o v) (base v) ++
  List.range' (startAt o v) (2*base v+1) ++ o.selected.eraseDups.map (name o v)

def appends (o : Origin) (v : Word) :=
  (freshIDs o v).map fun i => (i,(future o v).parents i)

theorem freshLaw (h : Valid S v o) : i∈freshIDs o v ↔ (future o v).fresh i := by
  simp only [freshIDs,List.mem_append,spareMem,List.mem_range'_1,List.mem_map,List.mem_eraseDups]
  constructor
  · rintro ((⟨x,p,_,rfl⟩|⟨a,b⟩)|⟨x,p,rfl⟩)
    · exact .inr ⟨x,p,rfl⟩
    · exact .inl ⟨a,by omega⟩
    exact .inr ⟨x,subset h.2.1 p,rfl⟩
  rintro (⟨a,b⟩|⟨x,p,rfl⟩)
  · exact .inl (.inr ⟨a,by omega⟩)
  by_cases q : x∈o.selected
  · exact .inr ⟨x,q,rfl⟩
  exact .inl (.inl ⟨x,p,q,rfl⟩)

theorem printLaw (h : Valid S v o) :
    (i,w)∈appends o v ↔ (future o v).fresh i ∧ (future o v).parents i=w := by
  simp only [appends,List.mem_map,freshLaw h,Prod.mk.injEq]
  exact ⟨fun ⟨_,a,e,b⟩ => e ▸ And.intro a b,fun ⟨a,b⟩ => ⟨i,a,rfl,b⟩⟩

def record (o : Origin) (v : Word) :=
  (v.eraseDups,emit v (owner v) true,emit v (owner v) false,
    appends o v,o.original,o.selected,o.original.map (name o v),
    o.selected.map (name o v),decide (o.selected=o.original),center v)

def run (k : Nat) (T S : List Word) :=
  (miss k T S).bind fun v => (locate S v).map fun a => record a v

#print axioms freshLaw
#print axioms printLaw
end HistoryReplay
end Envelope
