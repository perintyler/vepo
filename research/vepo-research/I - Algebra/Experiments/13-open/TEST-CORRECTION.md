2026-12-19T09:17:12Z
First simultaneous fixture consumed A→B in both hunks. The checker correctly rejected it, so the assertion expecting success raised an AttributeError. Keep that case as negative. Separate successive replacements using the freshly minted anchor, and use a retained X in a valid simultaneous case.
