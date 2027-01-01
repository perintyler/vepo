import QueryBudget
import KernelSharp

/- Executable observations only. No declarations in KernelSharp depend on them.
   The table below projects to sink columns and renumbers them starting at zero. -/
namespace Envelope
namespace Kernel

def sinkProjection (x j : Nat) : Option Nat := some (fee (block (had 1) 2) x j)

#eval Guarded.possible Guarded.localQuery sinkProjection [0,1,2,3] (List.range 7) [] 0
#eval Guarded.possible Guarded.localQuery sinkProjection [0,1,2] (List.range 7) [] 0
#eval (List.range 4).map (copiesAt (had 1) 2)
#eval [2,4,8,16,32].map volume

end Kernel
end Envelope
