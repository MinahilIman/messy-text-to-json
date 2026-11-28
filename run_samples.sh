#!/bin/sh
# runs every file in samples/ and saves the json to outputs/
for f in samples/*.txt; do
  name=$(basename "$f" .txt)
  echo "running $name"
  uv run extract.py "$(cat "$f")" > "outputs/$name.json" 2> "outputs/$name.log"
done
# empty text edge case (should fail with a clear message)
uv run extract.py "" > outputs/9_empty.json 2> outputs/9_empty.log
