import LinkMax
namespace Envelope
namespace HistoryDirect
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero

variable {on : Bool} {f F : Nat → Nat}

theorem maximal (s : u⊆v) (r : v⊆u) : (maxima H u).Perm (maxima H v) := by
  apply (List.perm_ext_iff_of_nodup ((Arms.distinct _).filter _) ((Arms.distinct _).filter _)).mpr
  intro i
  simp only [List.mem_filter,List.mem_eraseDups,decide_eq_true_eq]
  exact ⟨fun t => ⟨s t.1,fun j p => t.2 j (r p)⟩,fun t => ⟨r t.1,fun j p => t.2 j (s p)⟩⟩

theorem permPicks (s : u.Perm v) : Picks H u c ↔ Picks H v c := by
  simp only [Picks,s.length_eq,permBest s]

theorem carry (p : Ratio u v) (m : 2≤u.length) (q : 2≤v.length)
    (t : Same H G u) (o : Over I v) (e : Off I H G) : Same H G v := by
  have s := HistoryCover.support p (by omega)
  have r := HistoryCover.support (u:=v) (v:=u) (fun i => (p i).symm) (by omega)
  exact ⟨maximaEq o e,fun i => (HistoryBoth.proportional p m q).symm.trans
    ((t.2.1 i).trans (HistoryBoth.proportional p m q)),
    fun i => (permPicks (maximal s r)).symm.trans ((t.2.2 i).trans (permPicks (maximal s r)))⟩

theorem transfer (p : Direct u v) (m : Mixed v) (e : Off I H G)
    (y : Old I H G u) : Old I H G v := by
  obtain ⟨b,f,t,a⟩ := p
  intro F n o
  have s := HistoryCover.support a (HistoryAtom.positive m)
  have z : Named u (F ∘ f) := fun i l j q g => t _ l _ q
    (n _ (s (List.mem_map_of_mem l)) _ (s (List.mem_map_of_mem q)) g)
  have d : Over I ((u.map f).map F) := by
    intro i r
    obtain ⟨_,x,rfl⟩ := List.mem_map.mp r
    exact o _ (List.mem_map_of_mem (s x))
  have h : Same H G ((u.map f).map F) := by
    rw [List.map_map] at d ⊢
    exact y _ z d
  exact carry (HistoryCover.push a F) (by simpa using HistoryShape.two b)
    (by simpa using HistoryShape.two m) h o e

#print axioms maximal
#print axioms permPicks
#print axioms carry
#print axioms transfer
end HistoryDirect
end Envelope
