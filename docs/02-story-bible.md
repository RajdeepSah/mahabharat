# 2. Story bible

How the same people, clothes, voices and facts stay the same across episodes.

## Five locks

| What stays the same | How it is locked | Where |
|---|---|---|
| Faces and costumes | One approved picture sheet per character, attached to every request that shows them | [assets/library/characters/](../assets/library/characters/) |
| Wording | The same description and the same "keep" rule go into every prompt | [config/characters.yaml](../config/characters.yaml) |
| Style | One painting style, plus gold for the epic and teal for fiction | [config/look.yaml](../config/look.yaml) |
| Voice | One narrator setting per show, and one pronunciation list for names | [voices.yaml](../config/voices.yaml), [pronunciation.yaml](../config/pronunciation.yaml) |
| Story facts | Every epic line quotes its section, and each character has a "never" list | `katha check` |

**Why sheets come first.** In a [published test of story-video systems](https://arxiv.org/html/2512.16954v1), character consistency scored 7.99 out of 10 with every step in place, 5.78 without character references, and 0.55 without a starting picture for each clip. So the order is always sheet, then picture, then video.

**Do we need Blender?** Not now. The sheets solve faces and costumes, which is where viewers notice mistakes. Blender becomes useful when one place, such as the war camp, must be shown from many angles in the same episode.

## The characters

"From the text" is what the epic says. "Ours" is what we invented. Nobody should mistake the second for the first.

| | From the text | Ours | Never |
|---|---|---|---|
| **Karna** | Tall and radiant. As a baby his skin was "bright as burnished copper" (Vana 306) | Shoulder-length curls, close beard, burnt-orange shawl, sun pendant | Armour, earrings, scars, a crown |
| **Krishna** | Eyes like lotus leaves, a voice "deep as that of newly-risen clouds" (Udyoga 140, 141). His name means "dark" | Peacock feather and yellow silk, from later devotional tradition | Armour, weapons, a flute |
| **Radha** | Karna's foster mother, wife of the charioteer Adhiratha, "unparalleled on earth for beauty" (Vana 307) | Cream cotton, indigo shawl, terracotta beads | Gold, silk, a flute. She is not the Radha of the Krishna stories |
| **Duryodhana** | Master of the mace. He gave Karna a kingdom (Adi 138) | Tiered gold crown, turned-up moustache | Blue skin, peacock feathers |

Yudhishthira, Bhima and Arjuna appear in the pilot only as dark shapes against the light. That leaves us free to design them properly later.

## Facts that are easy to get wrong

- **The offer happens on Krishna's chariot, outside the city.** The scene by the river is Kunti's, later (Udyoga 140, 143, 144).
- **Karna has no armour, no earrings and no scars by now.** He gave the armour and earrings to Indra, who promised him no scar would remain (Vana 308).
- **He already knows who his mother is.** Krishna's secret is not news to him (Udyoga 141).
- **He asks Krishna to keep it hidden**, so none of the brothers may know in a later epic scene (Udyoga 141).
- **He expects his side to lose**, and says so (Udyoga 143).
- **He does not walk off alone.** He embraces Krishna, returns to his own gold-decked chariot, and rides back sad with the others (Udyoga 143).
- **The war starts seven days later**, at the new moon (Udyoga 142).
- **Krishna is here as an envoy**, so he carries no weapon.

## The look

Realistic people, painted. Think of late 1800s Indian oil painting: lifelike faces, visible brush strokes. We do not copy any living artist or any television version.

- **Clothes** are draped, not stitched. Nothing from the Mughal period or later.
- **Things** are made of wood, bronze, clay and stone. No modern props. JioHotstar's AI series was [mocked for modern furniture](https://www.businesstoday.in/trending/entertainment/story/ikea-us-time-bhi-raha-hoga-netizens-on-ai-mahabharat-series-with-modern-props-in-ancient-setting-500640-2025-11-03) in ancient rooms, so every frame gets checked for this.
- **Respect.** This is living scripture for many viewers. Krishna is shown with dignity, violence is implied and not shown, and fiction is never presented as the epic.

## Adding a character

1. Find what the text says: `katha book find <name> <word>`, then `katha book show <parva> <number>`.
2. Copy the prompt layout from [HOW-MADE.md](../assets/library/characters/HOW-MADE.md) and change the subject and costume.
3. Make the sheet, save it in `assets/library/characters/<name>/`, and look at it at full size.
4. Add the person to `config/characters.yaml` with their "never" list.
5. Approve it by setting `approved: true`. Until then `katha prompts` warns that shots with them should wait.
