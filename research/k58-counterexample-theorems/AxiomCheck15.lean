/-
Axiom status of the order-15 support-transport results.  Every line below must
print `[propext, Classical.choice, Quot.sound]` and nothing else: no `sorryAx`,
no `Lean.ofReduceBool`, so each statement is a kernel theorem (the finite
`decide +kernel` checks reduce in the kernel).
-/
import SupportTransport15

#print axioms K58.SupportTransport15.supports15_length
#print axioms K58.SupportTransport15.catalogue_sound
#print axioms K58.SupportTransport15.p4_complete
#print axioms K58.SupportTransport15.c5_complete
#print axioms K58.SupportTransport15.catalogue_pathDegrees
#print axioms K58.SupportTransport15.catalogue_c5_degrees
#print axioms K58.SupportTransport15.catU_four_complete
#print axioms K58.SupportTransport15.catU_five_complete
#print axioms K58.SupportTransport15.c5_four_subsets
#print axioms K58.SupportTransport15.support_mask_mem
#print axioms K58.SupportTransport15.support_mask_mem_of_pinned
#print axioms K58.SupportTransport15.four_support_path
#print axioms K58.SupportTransport15.ready_at_guard

#check @K58.SupportTransport15.support_mask_mem
#check @K58.SupportTransport15.four_support_path
