# ElevenLabs: plans, billing, and what the v4 voice accepts

Raw notes, gathered 28 Dec 2026 from ElevenLabs' own pages. If these disagree with the [docs](../../docs/), the docs are newer.

## Price and allowance

- Starter is $6 a month, or $1 for the first month. The banner says that offer ends January 12, and it can be used once. ([pricing](https://elevenlabs.io/pricing))
- Creator is $22 with 121,000 credits. Pro is $99 with 600,000. (same page)
- Through the API, v4 costs 1 credit per character. The Turbo and Flash models cost half. (same page)
- **The two official pages disagree on Starter.** The [main pricing page](https://elevenlabs.io/pricing) says 30,000 credits. The [API pricing page](https://elevenlabs.io/pricing/api) says $0.08 per 1,000 characters and 75,000 characters included. The budget uses the lower number.
- Stage directions and phonetic spellings [count as characters](https://elevenlabs.io/docs/help-center/account/general/how-is-character-length-calculated).
- Unused credits [roll over](https://elevenlabs.io/docs/help-center/account/general/how-does-credit-rollover-work), up to two months' worth, while you stay on the same plan.

## Can it bill more than the plan?

- Not by itself. The old automatic extra billing is [a legacy feature and is not offered on new plans](https://elevenlabs.io/docs/help-center/account/general/how-do-i-enable-usage-based-billing-for-my-account).
- New plans use prepaid credits: $5 minimum, valid 12 months. ["PAYG is a prepaid model with no overage charges."](https://elevenlabs.io/docs/overview/administration/pay-as-you-go)
- The one exception is **Auto Top Up**, which charges your card when the balance runs low. It is something you switch on, so leave it off.
- An API key can be given [its own credit limit](https://elevenlabs.io/docs/api-reference/authentication) and restricted to certain features.
- After [cancelling](https://elevenlabs.io/docs/help-center/account/payment-billing/can-i-pause-my-subscription) you keep your voices but cannot use cloning, and unused credits are lost.

## The v4 voice

- It has [two settings only](https://elevenlabs.io/docs/overview/capabilities/text-to-speech/eleven-v4): stability and similarity. Style and speed do not exist in v4.
- It [reads phonetic spelling between slashes](https://elevenlabs.io/docs/overview/capabilities/text-to-speech/best-practices), such as "/jʊˈdɪʃtɪɹə/". Our pronunciation list is sent this way.
- It follows directions in square brackets, such as [Low, urgent voice].
- **Accents.** When you clone a voice and generate the same language, regional accents are kept. "Foreign accents are a known exception" and can come out sounding more native. If your accent matters to you, listen for this in the voice test.
- **Recording advice.** One to two minutes, one speaking style, no background noise. v4 copies flaws in the recording too.
- The models page says v4 is "available via the Text to Dialogue API", while the pronunciation guide's code samples call the ordinary text-to-speech address with v4. Our code uses the ordinary address. The first real call will settle it.
