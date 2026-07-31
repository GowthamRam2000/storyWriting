# GPT Sol and GPT Terra in Indian Empires

## Why use two creative agents?

Long-form fiction fails differently from a short completion. A page can sound polished while the whole story repeats itself, loses its central object, rewards a child implausibly, flattens conflict into a lesson, or ends without emotional consequence.

Indian Empires therefore used two specialized GPT collaborators for selected agent-authored and editorial batches. Their responsibilities were deliberately separated so that the same voice did not both write a draft and excuse its weaknesses.

## Roles

### GPT Sol: story architect and lead writer

Sol was used for work that benefits from sustained creative attention:

- turning an empire, period, occupation, and material object into a dramatic premise;
- building a protagonist with a concrete want, fear, limitation, and choice;
- drafting complete scenes in a clear young-reader voice;
- preserving continuity across pages;
- repairing weak transitions, over-explanation, repeated imagery, and unearned endings;
- making targeted edits without casually rewriting a story that already works.

Sol's objective was not to imitate a living author. It was to apply durable craft principles: concrete observation, active scenes, distinct characters, controlled rhythm, restraint, and emotional consequences that emerge from the plot.

### GPT Terra: adversarial editor and verifier

Terra was used to find reasons a fluent story should *not* be published yet:

- contradictions in names, relationships, objects, geography, and chronology;
- implausible authority, reward, rescue, or coincidence;
- modern institutional or therapeutic language inside historical narration;
- repeated model-like constructions and abstract moral summaries;
- religious or political framing that needed more care;
- claims presented with more certainty than the evidence supports;
- image prompts or illustrations that omitted the central action or changed a character's role.

Terra produced concrete findings, not a replacement story. Repairs were kept narrow unless the underlying structure was unsound.

## Human-directed workflow

```mermaid
flowchart LR
    A["Historical constraints and story memory"] --> B["GPT Sol: premise and draft"]
    B --> C["Deterministic quality gates"]
    C --> D["GPT Terra: adversarial review"]
    D --> E["Targeted repair"]
    E --> C
    C --> F["Human read and publish decision"]
    F --> G["Illustration and visual review"]
```

The human operator retained the publish decision. A detector pass was necessary but never treated as proof of literary quality. Likewise, a strong literary read did not override a real continuity, safety, or historical-plausibility defect.

## How this relates to the runtime pipeline

Sol and Terra are part of the curated **agent-authored/editorial workflow**. They are not required to run the web application and are not silently called when a reader opens a story.

The production pipeline is environment-driven and can assign different providers to outline generation, page writing, story repair, QA, image prompting, and illustration. The current example configuration uses Vertex AI/Gemini for structured planning and QA, GLM through Ollama for selected prose stages, and Sarvam for authenticated reader questions. See [`backend/cloudrun.env.example.yaml`](../backend/cloudrun.env.example.yaml).

This separation matters:

- the website remains reproducible without private agent sessions;
- provider credentials stay server-side;
- model comparisons can change one stage at a time;
- curated stories can receive deeper editorial attention than bulk generation;
- reviewers can distinguish product architecture from development-time collaboration.

## Quality and safety boundaries

- The stories are historical fiction, not textbooks or primary sources.
- Historical grounding constrains the setting; it does not turn invented characters into facts.
- Politically or religiously sensitive material receives an explicit review before publication.
- Young protagonists may take risks, but implausible adult approval or reward is treated as a craft problem.
- Illustrations should be recognizably storybook art and should not resemble identifiable real people.
- Credentials, private transcripts, local agent instructions, and unpublished review artifacts are excluded from the public repository.

## Reproducibility

The public repository contains the application, pipeline, deterministic quality detectors, configuration templates, publishing tools, and curated benchmark samples. It does not include private GPT session transcripts or all commercial story content. This preserves reader privacy, credentials, and the project's separate content license while still making the engineering method inspectable.

## Limits

No model name guarantees good fiction or correct history. Sol and Terra improved role separation and editorial pressure, but they did not eliminate the need for human judgment. The most reliable result came from combining independent critique, deterministic checks, narrow repair passes, and direct reading of the complete story.
