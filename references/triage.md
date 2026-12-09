# Triage rules

## Types
| Type | When |
|---|---|
| 🐞 Bug | Something is broken, wrong or inconsistent: misaligned, cut-off text, wrong color vs the system, broken link/prototype, typo, accessibility failure. |
| ✏️ Change | A request to alter the design: "make it bigger", "use the blue", "swap these", "add a back button". |
| ❓ Question | Asks for information or a reason: "why…?", "is this final?", "what happens on mobile?" |
| ✅ Decision | Settles something: "approved", "go with option B", "final", "let's keep it", a client sign-off. |
| 💬 General | Praise, FYI, discussion with no action. |
| 🤔 Unclear | See below. Takes priority over the other types. |

A thread takes the type of its latest unanswered request. A ✏️ thread whose last reply is "approved" becomes ✅.

## Unclear
Unclear when the comment lacks one of **what** (which element), **how** (what change), or **how much** (a measurable target) and the pin + screenshot don't supply it. Examples: "make it pop", "fix this", "not sure", "hmm", a lone emoji, "like we discussed". Draft one short question that offers 2–3 concrete options, e.g. "Happy to — should the headline be bigger (40 → 48 px), bolder, or a stronger color?"

## Priority
- **High:** from a client; contains urgent/asap/blocker/deadline/launch; a 🐞 on a primary flow (checkout, sign-up, login, payment); waiting on us > `staleDays`.
- **Medium:** teammate ✏️ or ❓; 🐞 elsewhere.
- **Low:** 💬, nice-to-haves ("maybe", "later", "nit").

## Duplicates and conflicts
- Duplicate: same element (same node or overlapping pin) and the same intent. Merge; list all authors.
- Conflict: same element, opposite intents ("bigger" vs "smaller", "blue" vs "keep grey"). Mark ⚠️, list both sides with authors, propose who decides (client > lead > others).
