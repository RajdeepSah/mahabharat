# 1. Format and pilot

## The format: one true scene, one "what if?"

Each episode retells one real scene from the Mahabharata, then changes a single choice and follows it. The promise to the viewer is simple: **you always know which part is the epic and which part is ours.**

| Beat | Pilot time | What it has to do | In the pilot |
|---|---|---|---|
| Hook | 0 to 10 s | State something that sounds impossible | "Seven days before the war, Karna was offered the winning side." |
| Secret | 10 to 21 s | Raise the stakes | "You are Kunti's firstborn. The five men you came to fight are your brothers." |
| Temptation | 21 to 30 s | Let us see the prize | A golden vision: one brother fans him, one holds his umbrella, one drives his chariot |
| Turn | 30 to 42 s | Go quiet, then surprise | "Karna already knew." Then Radha, who fed him |
| Cost | 42 to 55 s | Show the price of the choice | "Hide this. If Yudhishthira learns who I am, he will give me the throne." |
| Payoff | 55 to 65 s | Land the feeling | He holds Krishna close, and goes back to the losing side |
| Crack | 65 to 71 s | Open the door to fiction | "But what if he had stayed on the chariot?" |

These times come from the real test render with the stand-in voice. Every cut is tied to a spoken word, so a slower or faster narrator moves them automatically.

## How viewers can tell epic from fiction

1. **A tag on every frame.** Gold "FROM THE EPIC" or teal "WHAT IF · FICTION".
2. **Colour.** The epic is painted in gold and umber. Fiction is teal and silver.
3. **The crack.** The gold picture breaks like glass and the teal world shows through. This is the show's signature.
4. **The description.** It lists the book sections used, what we changed, and which lines we invented.

The code backs this up. An "epic" line must quote its section word for word, a changed line must say what changed, and a fiction shot cannot be rendered without its tag.

## The ideas I weighed

Twelve scenes are in the [scene bank](../research/scenes.yaml), each with a checked quote. Run `katha scenes` to see them ranked. These were the finalists:

| Idea | Why it is strong | Why it is not the pilot |
|---|---|---|
| **Karna refuses the throne** (Udyoga 140 to 143) | A huge offer, a quiet no, and a reason anyone understands | Chosen |
| **What if Karna switched sides?** | The question fans already argue about | It only hurts once you have seen him refuse, so it became the ending |
| Always Five (Udyoga 144 to 146) | Kunti begs him to spare her sons, and he makes a promise with a hole in it | Better as episode 3, once we know Karna |
| The Beggar at Noon (Vana 308) | He cuts the armour off his own body and gives it away | Hard to show without gore |
| He Only Knew the Way In (Drona 33, 73) | The best suspense in the war | Large battle scenes, so the most expensive |
| How to Kill Me (Bhishma 108) | An old man tells the boys he raised how to beat him | Needs the audience to know Bhishma first |
| The Fee (Adi 134) | A teacher asks his best student for a thumb | It is about caste, and deserves more than 70 seconds |

## The pilot: "The Man Who Was Offered Everything"

It joins the first two ideas: the refusal is the story, and the switch is the cliffhanger.

| Line | Narration | Basis |
|---|---|---|
| 1 | Seven days before the war, Karna was offered the winning side. Krishna took him up on his own chariot, and told him a secret. | Epic: Udyoga 140, 141, 142 |
| 2 | You are no charioteer's son. You are Kunti's firstborn. The five men you came to fight are your brothers. And the crown is yours. | Epic, shortened: Udyoga 140 |
| 3 | Yudhishthira will fan you. Bhima will hold your umbrella. Arjuna will drive your chariot. | Epic: Udyoga 140 |
| 4 | Karna already knew. | Epic: Udyoga 141 |
| 5 | But when Kunti gave him up, a charioteer's wife named Radha fed him. He would not trade her for the whole earth. | Epic, shortened: Udyoga 141 |
| 6 | He asked one thing. Hide this. If Yudhishthira learns who I am, he will give me the throne. And I would hand it to Duryodhana, who made me a king. | Epic: Udyoga 141, Adi 138 |
| 7 | He knew which side would lose. He held Krishna close, and said they would meet again in heaven. Then he went back. | Epic: Udyoga 143 |
| 8 | But what if he had stayed on the chariot? | **Fiction** |

The working files are [script.yaml](../episodes/ep001/script.yaml) and [shots.yaml](../episodes/ep001/shots.yaml).

**One thing we left out on purpose.** In Udyoga 140, Krishna's offer also includes Draupadi as a wife. Saying that in one line of a 70-second film would sound flippant, so the film skips it. If a viewer raises it, they are right about the text.

## The six-minute version

| Time | Beat |
|---|---|
| 0:00 | Hook, over the strongest picture |
| 0:20 | Who these people are, in three sentences |
| 0:50 | Scene one: the pressure |
| 2:00 | Scene two: the choice |
| 3:20 | The crack |
| 3:30 | What if: the first consequence |
| 4:40 | What if: the consequence nobody wanted |
| 5:30 | Back to gold: what the epic says happened instead |
| 5:50 | The next question |

Two limits to know about:

- Facebook only accepts [3 to 90 second Reels](https://developers.facebook.com/documentation/video-api/guides/reels-publishing) through its API, so a six-minute episode goes there as a normal video.
- The renderer only makes vertical video today. A wide 16:9 layout for six-minute episodes still has to be built.

## A first season that reuses its art

| # | Episode | New characters |
|---|---|---|
| 1 | The Man Who Was Offered Everything | Karna, Krishna, Radha, Duryodhana (done) |
| 2 | What if Karna switched sides? | None |
| 3 | Always Five | Kunti |
| 4 | The Beggar at Noon | Indra |
| 5 | Why Is Krishna Dancing? | Ghatotkacha, Yudhishthira |
| 6 | He Only Knew the Way In | Abhimanyu, Drona, Jayadratha |

A picture to save for episode 3: in Udyoga 144, Kunti waits behind Karna while he prays, standing in the shade of his cloth until the sun has heated his back.
