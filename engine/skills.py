"""A single registry drives profiles, agent hints and manual selection."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# Each record is a purpose, a counterexample and the evidence for completion.
CARDS = {
    "sharpen": ("Rewrite a request", "implementation is already requested", "One usable brief with acceptance checks. Do not execute it."),
    "architect": ("Compare system designs", "a local edit has an established pattern", "Recommend one boundary after comparing two options against the same failure and rollout constraints."),
    "how": ("Trace behavior or ownership", "the question asks for historical reasons", "Read-only walkthrough anchored to real paths and an example input."),
    "why": ("Investigate past decisions", "only current behavior matters", "Cite authorized history and distinguish recorded reasons from inference."),
    "teach": ("Explain a subsystem to a learner", "a short factual answer suffices", "Use one verified example. Keep historical uncertainty explicit."),
    "interrogate": ("Challenge a design or diff", "ordinary self-review suffices", "Verified counterexamples and separate untested risks. No edits."),
    "unslop": ("Edit prose for clarity", "the target is a visual layout", "Return concise text with meaning, qualifications and technical terms preserved."),
    "tdd": ("Reproduce a defect with a test", "there is no practical isolated check", "Failure for the intended reason, then passing result or a concrete blocker."),
    "repo-map": ("Orient in a new project", "the owning path is already known", "An evidence-backed entry point, test and unresolved questions."),
    "ss-review": ("Review changes and edge cases", "a tiny edit only needs a diff check", "Actionable findings ordered by severity with evidence. Respect review-only mode."),
    "backend-systems": ("Change services, data or workers", "the change is client-only", "Trace an invariant to its writers and verify success and failure paths."),
    "ss-frontend": ("Design or build web UI, redesign existing sites and deliver editable Figma screens", "a backend-only task has no UI impact", "Working interaction with tested states, measured views or explicit visual gaps."),
    "ss-fullstack": ("Change a contract across UI and server", "only one side changes internally", "Verify one success and one failure across the same boundary with compatible consumers."),
    "designer": ("Choose site identity and layout", "only one alignment needs correction", "Compare two compositions, choose one and check it against the visitor's job."),
    "animator": ("Design motion or scroll scenes", "a still state is sufficient", "Show interruption, reduced-motion fallback and measured or unverified pacing."),
    "design-library": ("Compare UI systems, visual resources and motion libraries", "the local primitive already suffices", "Justify one option against a cheaper alternative and check compatibility."),
    "visualize": ("Explain data or a mechanism visually", "plain text explains it faster", "Check actual values and provide a text equivalent."),
    "sprite-stacking": ("Build a layered sprite turntable", "a true 3D model is necessary", "Verify silhouette, pivot, pause and cleanup."),
    "ui-review": ("Critique rendered UI", "reviewing prose or service code", "Evidence by viewport, action and state, with a prioritized fix."),
    "plan": ("Clarify or decompose a complex task", "the path is obvious", "A bounded sequence with acceptance criteria and the first falsifiable assumption."),
    "diagnose": ("Isolate a failure or flaky result", "the fix is a known typo", "Reproduction, first divergence, regression check and remaining uncertainty."),
    "performance": ("Improve measured latency, throughput or memory", "no symptom or performance goal exists", "Comparable before and after measurements plus a correctness check."),
    "security-review": ("Check trust boundaries defensively", "there is no security impact", "Explain access decisions and safe local negative test evidence. No live probing."),
    "delivery": ("Assess a PR, release or migration rollout", "an ordinary implementation needs only local tests", "Go or hold with evidence, reversibility and monitoring. No implicit publishing."),
    "maintenance": ("Refactor code or change dependencies", "behavior is the primary change", "Preserved contracts, scoped delta and relevant tests or compatibility evidence."),
    "verification": ("Design tests and regression coverage", "one existing test directly covers the change", "Risk-to-check mapping, results and material gaps."),
    "docs": ("Write technical docs or a handoff", "a short completion summary suffices", "Reproducible steps, evidence and the next unresolved action."),
}
PSTACK = "how why teach sharpen architect interrogate unslop tdd".split()
SHARED = set(PSTACK + "repo-map ss-review diagnose plan performance security-review delivery maintenance verification docs".split())
FRONT = set("designer animator design-library sprite-stacking visualize ui-review ss-frontend".split())
PROFILES = {
    "minimal": set("repo-map ss-review diagnose verification".split()),
    "frontend": SHARED | FRONT,
    "backend": SHARED | {"backend-systems"},
    "fullstack": set(CARDS),
    "focused": {"repo-map", "backend-systems", "ss-fullstack", "ui-review"},
}
GROUPS = [
    ("Explain, rationale, teach", "how why teach"),
    ("Rewrite a brief, plan, system design", "sharpen plan architect"),
    ("Isolate a failure, test first, speed", "diagnose tdd performance"),
    ("API or worker, web UI or Figma, client and server contract", "backend-systems ss-frontend ss-fullstack"),
    ("Art direction, motion, UI library choice", "designer animator design-library"),
    ("Diagram, sprite, visual critique", "visualize sprite-stacking ui-review"),
    ("Review a diff, challenge assumptions, access review", "ss-review interrogate security-review"),
    ("Navigate, refactor, test, ship", "repo-map maintenance verification delivery"),
    ("Technical writing, prose edit", "docs unslop"),
]

def select(profile, requested=()):
    if profile == "custom":
        names = set(requested)
    elif profile in PROFILES and not requested:
        names = PROFILES[profile]
    else:
        raise ValueError("Use --profile custom with --skills, or a named profile without --skills.")
    if not names or not names <= CARDS.keys():
        raise ValueError("Choose valid skills with the skills command. Unknown: " + ", ".join(sorted(names-CARDS.keys())))
    return sorted(names)

def guide(names, base):
    # Keep the public signature. Only the optional index varies by profile.
    return (ROOT/"core/guide.md").read_text(encoding="utf-8").replace("@KIT@", base)

def index(names):
    selected = set(names)
    lines = ["# Optional workflows", "", "Open skills/NAME/SKILL.md relative to this index.", ""]
    for labels, keys in GROUPS:
        for cue, name in zip(labels.split(", "), keys.split(), strict=True):
            if name in selected:
                lines.append(f"- {name} — {cue}")
    return "\n".join(lines) + "\n"

def load(name):
    if name not in CARDS:
        raise ValueError("Unknown skill")
    path = ROOT/"skills"/name/"SKILL.md"
    text = path.read_text(encoding="utf-8")
    if not text.startswith(f"---\nname: {name}\ndescription: ") or "\n---\n" not in text[4:]:
        raise ValueError("Malformed skill: " + name)
    return text

def references(name):
    """Map each companion note's short name to its Markdown file."""
    load(name)
    folder = ROOT/"skills"/name
    return {p.stem: p for p in sorted(folder.rglob("*.md")) if p.name != "SKILL.md"}

def reference(name, key):
    notes = references(name)
    if key not in notes:
        raise ValueError(f"No reference {key} in {name}. Available: " + (", ".join(notes) or "none"))
    return notes[key].read_text(encoding="utf-8")
