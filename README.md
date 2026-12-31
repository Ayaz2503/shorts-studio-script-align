# Shorts Studio: Script Alignment
Initial public release of an offline script-alignment component.

This is an extracted, genuine component of the Shorts Studio editor. Given a script and word-level transcripts of multiple takes, it matches requested lines to recorded speech, proposes cut intervals, rejects missing lines, avoids reusing the same words, and remaps caption timestamps to the edited sequence.

Python 3.10 or newer. Standard library only; no API, credentials, media, network or model downloads. No embedded private or third-party footage. It does not transcribe, render, or perform semantic understanding. The matching is heuristic and may need human review, especially on noisy transcripts.

## Run tests
```sh
python -m unittest -v
```

## Example
```python
from shorts_align import units_for, caption_words
analysis = {"sources": [{"source": "take-1", "info": {"duration": 3}, "words": [
    {"word": "Hello", "start": 0.1, "end": 0.4},
    {"word": "world", "start": 0.5, "end": 0.9},
]}], "spoken_script": "Hello world"}
units = units_for(analysis, "Hello world")
cuts = [piece for unit in units for piece in unit["pieces"]]
print(units)
print(caption_words(analysis, cuts, 30))
```

Each source has a unique label, positive duration in seconds and ordered word timestamps. Inputs are trusted transcript data. Review proposed cuts before use. This module is extracted from the actual private application, not a new unrelated demo.

## License and scope
Licensed under MIT; see LICENSE. The entire original project, configurations, integrations, private media, and assets are excluded. Current tests are synthetic and do not establish external adoption.
