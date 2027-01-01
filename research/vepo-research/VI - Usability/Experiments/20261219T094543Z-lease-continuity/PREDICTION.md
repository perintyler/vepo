# Combined hook ownership and background lease continuity

The final hook candidate prevents retired bindings from changing a replacement Slot. The standalone process-group candidate preserves the owning background lease when its launcher group receives SIGHUP. Both are needed to keep the appropriate lease available across a launcher failure and later callbacks.

Apply the standalone patch over the exact reviewed hook candidate in a new local Delta. Verify both final files, direct lifecycle and publication-race controls, the earlier native hook replay, and the two process-group cases before and after startup acknowledgement. Preserve the independent standalone revisions and the two already-queued Linux inputs.
