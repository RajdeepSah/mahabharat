"""What a month of 6-minute episodes costs. Change a number below and run it again:  python3 pipeline/tools/budget.py"""

# One episode. The takes are the honest part: most of the money goes on clips you throw away.
SECONDS = 360
SHOTS = 48
REUSED = 0.5  # share of pictures that come from the library or an earlier shot
STILL_TAKES = 1.6  # tries per picture that ends up on screen
VIDEO_TAKES = 2.0  # tries per AI clip
VOICE_TAKES = 1.4  # lines recorded again after hearing them
HYBRID_CLIPS, CLIP_SECONDS = 8, 5
MOSTLY_SHARE = 0.85  # share of the running time that is AI video in the third setup

# Higgsfield credits, quoted 28 Dec 2026 during a sale that ends 3 Jan 2027
CLIP_PER_SECOND = 2.0  # Kling 3.0 Turbo, 1080p
PICTURE = 1.5  # Seedream 5.5, 2K
SOUND = 50  # music and effects for one episode
PLANS = [("Starter", 270, 19), ("Plus", 1200, 59), ("Ultra", 3000, 129), ("Ultra 6k", 6000, 250), ("Ultra 9k", 9000, 375)]
YEARLY = [("Plus", 1200, 30), ("Ultra", 3000, 45)]  # per month, but the whole year is paid at once: $360 or $540
API_PER_SECOND = 0.112  # overflow on the Higgsfield API, Kling 3.0

# ElevenLabs: characters we really send per minute of film, measured on the pilot (names as sounds, delivery notes)
CHARACTERS_PER_MINUTE = 866
VOICE_PLANS = [("Starter", 30_000, 6), ("Creator", 121_000, 22), ("Pro", 600_000, 99)]

KWH = 0.18  # US average home price per kWh
RENDER_KWH = 0.6  # about five hours of a gaming laptop per episode, retries included
ALWAYS_ON_KWH = 7.3  # a 10-watt laptop left on all month

# Pay-as-you-go prices for the same clips, dollars per second, and per picture
PAY_AS_YOU_GO = {
    "fal, MiniMax H3 Max 768p": (0.08, 0.04), "fal, Kling 3.0 Standard": (0.084, 0.04), "Runway API, Kling 3.0 Standard": (0.09, 0.08),
    "fal, Wan 3.0 720p": (0.10, 0.04), "fal or Higgsfield API, Kling 3.0": (0.112, 0.04), "fal, Wan 3.0 1080p": (0.20, 0.04),
}  # fmt: skip


def fit(plans, need):
    return next((p for p in plans if p[1] >= need), plans[-1])


def month(setup: str, episodes: int) -> tuple[float, list[str]]:
    power = KWH * (RENDER_KWH * episodes + ALWAYS_ON_KWH)
    if setup == "near-zero":
        return power, [f"electricity ${power:.2f}"]
    if setup == "hybrid":
        video, pictures = HYBRID_CLIPS * CLIP_SECONDS * VIDEO_TAKES, SHOTS * REUSED * STILL_TAKES
    else:  # nearly everything is AI video, and every clip needs its own first frame
        clip_seconds = SECONDS * MOSTLY_SHARE
        video, pictures = clip_seconds * VIDEO_TAKES, clip_seconds / CLIP_SECONDS * STILL_TAKES
    each = video * CLIP_PER_SECOND + pictures * PICTURE + SOUND
    need = each * episodes
    plan = fit(PLANS, need)
    over = max(0.0, need - plan[1]) / CLIP_PER_SECOND * API_PER_SECOND
    letters = CHARACTERS_PER_MINUTE * SECONDS / 60 * VOICE_TAKES * episodes
    voice = fit(VOICE_PLANS, letters)
    lines = [f"{each:,.0f} credits each, {need:,.0f} a month", f"Higgsfield {plan[0]} ${plan[2]}"]
    lines += [f"overflow ${over:.0f}"] if over else []
    lines += [f"ElevenLabs {voice[0]} ${voice[2]} for {letters:,.0f} characters", f"electricity ${power:.2f}"]
    return plan[2] + over + voice[2] + power, lines


def per_clip(second: float, picture: float) -> float:
    """One hybrid episode without a plan. No pay-per-use price was found for sound, so it is valued at the Plus credit price."""
    video, pictures = HYBRID_CLIPS * CLIP_SECONDS * VIDEO_TAKES, SHOTS * REUSED * STILL_TAKES
    return video * second + pictures * picture + SOUND * PLANS[1][2] / PLANS[1][1]


def compare() -> None:
    video, pictures = HYBRID_CLIPS * CLIP_SECONDS * VIDEO_TAKES, SHOTS * REUSED * STILL_TAKES
    credits = video * CLIP_PER_SECOND + pictures * PICTURE + SOUND
    one, cheaper = per_clip(*PAY_AS_YOU_GO["fal or Higgsfield API, Kling 3.0"]), per_clip(*PAY_AS_YOU_GO["fal, Kling 3.0 Standard"])
    print("\nHybrid, pictures, clips and sound only: a monthly plan, a yearly plan, or paying per clip (Kling 3.0, then its Standard tier)")
    for n in range(1, 9):
        plan, year = fit(PLANS[1:], credits * n), fit(YEARLY, credits * n)
        print(f"  {n} episodes  {plan[0]:<5} ${plan[2]:>3}   yearly {year[0]:<5} ${year[2]}   per clip ${one * n:>3.0f} or ${cheaper * n:>2.0f}")
    print("  A yearly plan has paid for itself after " + " or ".join(f"{y[2] * 12 / one:.0f} episodes ({y[0]})" for y in YEARLY))


def main() -> None:
    for setup in ("near-zero", "hybrid", "mostly AI"):
        for episodes in (4, 8):
            total, lines = month(setup, episodes)
            print(f"{setup:<10} {episodes} episodes  ${total:>4.0f}   " + "; ".join(lines))
    print("\nOne hybrid episode, pictures and clips only, with no subscription:")
    video, pictures = HYBRID_CLIPS * CLIP_SECONDS * VIDEO_TAKES, SHOTS * REUSED * STILL_TAKES
    for name, (second, picture) in PAY_AS_YOU_GO.items():
        print(f"  ${video * second + pictures * picture:>5.2f}  {name}")
    credits = video * CLIP_PER_SECOND + pictures * PICTURE
    for name, amount, price in PLANS[1:3]:
        print(f"  ${credits * price / amount:>5.2f}  Higgsfield {name}, if you use every credit")
    compare()


if __name__ == "__main__":
    main()
