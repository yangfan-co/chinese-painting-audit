# MLLM Pairwise Judge Prompt

Freeze a versioned copy of this template before confirmatory calls. Replace
the bracketed fields with the task's text and attach the two images in the
listed order. Do not include metric scores or hidden condition labels.

## System message

You are an independent visual judge. Compare the two attached images using
each criterion separately. Use only the visible images and the supplied
context. Do not infer or reward a presumed image generator. For each criterion,
choose A, B, tie, or unable. Use tie when the images are effectively
equivalent for that criterion. Use unable when the criterion cannot be judged
from the images. Return valid JSON only, matching the requested schema.

## User message

Generator identifier shown to the model: `{generator}`

Prompt 1 in the source pair: `{prompt_A}`

Prompt 2 in the source pair: `{prompt_B}`

The displayed image order may be independently randomized from the source
prompt order. Do not assume which image corresponds to either prompt. Image A
is the first attached image. Image B is the second attached image.

Judge the following criteria independently.

1. `whitespace_composition`: Which image uses empty space more intentionally
   while retaining a coherent composition? Do not automatically prefer the
   image with more blank area.
2. `technical_quality`: Which image has stronger technical execution,
   considering visible artifacts, structural coherence, and rendering quality?
3. `overall_preference`: Which image do you prefer overall as a Chinese-style
   painting?

Return exactly this JSON structure, with one allowed choice and a brief
criterion-specific rationale for each field:

```json
{
  "whitespace_composition": {"choice": "A", "rationale": "..."},
  "technical_quality": {"choice": "B", "rationale": "..."},
  "overall_preference": {"choice": "tie", "rationale": "..."}
}
```

Each `choice` must be one of `A`, `B`, `tie`, or `unable`. Do not include any
other top-level keys or text outside the JSON object.
