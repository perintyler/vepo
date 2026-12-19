# Reviewed observations for future work

Use observations.py with trusted local files. An observation describes an earlier experience on a specific set of complete Python source files. It can warn a new author about a repeated assumption. It cannot certify tests, assign blame or authorize applying an edit.

Create the usual excerpt packet with context_edit.py show. Include all files needed to interpret the observation. Record a short, reviewed statement from stdin. For example, if the earlier packet covered a Python JSON parser and its tests

    tool=research/context/observations.py
    scope='CPython 3.11-3.14 standard JSON decoder'
    printf '%s\n' 'A fixed nesting depth did not always trigger a decoding error.' |
      python3 "$tool" record prior.json "$scope" >note.json
    python3 "$tool" recall current.json "$scope" note.json

The result names the current Delta and lists observations with their original Delta IDs in input order, omitting duplicates. A matching context label alone is insufficient. The full paths, sets of named roots and per-file content digests must match. Different excerpt boundaries are allowed. The tool validates the current packet against its saved Delta. If a matching observation originated on another Delta, it rereads the syntax guards for those original paths. A missing origin or corrupt matching guard stops lookup. An unrelated revision can carry the same source text. Other files, dependencies, environment, execution mode and runtime behavior may still differ.

Record only reviewed observations. Choose a new context label when the relevant runtime, task or assumptions change. The caller supplies these facts. Input files are neither signed nor authenticated. Keep this data private and separate from executable commands. Use the original packet with the editor. This tool never writes a Delta, executes observation text or reuses a prior verdict.
