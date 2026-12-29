"""The commands. Run `katha --help`."""

from __future__ import annotations

import argparse
import sys
import time

from . import paths


def cmd_check(args) -> int:
    from . import validate
    from .models import load_script, load_shots

    folder = paths.episode_dir(args.episode)
    problems = validate.check_all(load_script(folder), load_shots(folder))
    print("\n".join(f"- {p}" for p in problems) or f"{args.episode}: every quote, label and continuity rule passes")
    return bool(problems)


def cmd_prompts(args) -> int:
    import json

    from . import prompts
    from .models import load_shots

    wanted = [r for r in prompts.requests(load_shots(paths.episode_dir(args.episode))) if args.shot in (None, r.shot)]
    if args.json:
        print(json.dumps([r.__dict__ for r in wanted], indent=2, ensure_ascii=False))
        return 0
    for r in wanted:
        print(f"## {r.makes}\n\n{r.prompt}\n\nimages: {', '.join(r.images) or 'none'}\n")
    clips = sum(r.makes.endswith(".mp4") for r in wanted)
    print(f"{len(wanted) - clips} pictures and {clips} clips")
    if waiting := sorted({name for r in wanted for name in r.waiting}):
        print(f"Do not make these yet. Designs waiting for approval: {', '.join(waiting)}")
    return 0


def cmd_render(args) -> int:
    from . import qc, state
    from .render import render

    began = time.time()
    quality = "draft" if args.draft else "final"
    video, timeline = render(args.episode, args.voice, args.lang, args.placeholders, quality, args.workers)
    results = qc.inspect(video, timeline)
    for r in results:
        print(f"  {'pass' if r.ok else 'FAIL'}  {r.name}: {r.detail}")
    sheet = qc.contact_sheet(video, timeline, video.with_name(video.stem + "-shots.jpg"))
    print(f"  one frame per shot: {sheet.relative_to(paths.ROOT)}")
    failed = [r.name for r in results if not r.ok]
    state.set_episode(args.episode, "draft" if failed or args.placeholders or args.draft else "review",
                      f"failed checks: {', '.join(failed)}" if failed else "", file=str(video.relative_to(paths.ROOT)))  # fmt: skip
    print(f"done in {time.time() - began:.0f}s")
    return bool(failed)


def cmd_approve(args) -> int:
    from . import autopilot, state

    sha = autopilot.approve(args.episode, args.edits)
    print(f"{args.episode} approved ({state.episode(args.episode)['file']}, {sha[:10]}). Clean streak: {autopilot.streak()}")
    return 0


def cmd_publish(args) -> int:
    import json

    from . import autopilot

    result, body = autopilot.publish(args.episode, args.platform, args.live)
    print(json.dumps(body, indent=2, ensure_ascii=False))
    print(f"\n{args.platform}: " + ("dry run, nothing was sent" if result == "dry-run" else f"uploaded as {result}"))
    return 0


def cmd_retry(args) -> int:
    from . import autopilot

    print(f"{args.episode} is back in line for {' and '.join(autopilot.retry(args.episode))}")
    return 0


def cmd_login(args) -> int:
    from getpass import getpass

    import httpx

    from . import login

    with httpx.Client(timeout=60) as client:
        if args.platform == "youtube":
            login.youtube(client)
            print("YouTube sign-in saved to .env")
        else:
            token = getpass("Paste the short-lived user token from Meta's Graph API Explorer (it stays hidden): ")
            print(f"Page token for '{login.facebook_page(client, token.strip())}' saved to .env")
    return 0


def cmd_spend(args) -> int:
    from decimal import Decimal

    from . import budget, state

    if args.action == "add":  # for jobs made by hand in the Higgsfield connector
        for _ in range(args.times):
            budget.settle(budget.reserve(args.episode, args.shot, args.item, args.quantity), args.ref)
    elif args.action == "refund":
        budget.refund(args.entry, args.ref or "refunded by provider")
    totals: dict[str, Decimal] = {}
    for r in state.rows("SELECT * FROM spend ORDER BY id"):
        print(f"{r['id']:>4}  {r['created'][:16]}  {r['episode']}  {r['shot']:<22} {r['item']:<30} {r['amount']:>7} {r['unit']:<10} {r['status']}")
        if r["status"] != "refunded":
            totals[r["unit"]] = totals.get(r["unit"], Decimal(0)) + Decimal(r["amount"])
    print("total: " + (", ".join(f"{v} {k}" for k, v in totals.items()) or "nothing spent"))
    return 0


def cmd_status(args) -> int:
    from . import autopilot, state

    print("PAUSED" if paths.PAUSE.exists() else "running", f"| clean approvals in a row: {autopilot.streak()} of {autopilot.STREAK}")
    for r in state.rows("SELECT * FROM episodes ORDER BY id"):
        print(f"{r['id']}  {r['status']:<10} {r['file']}  {r['reason']}")
    for r in state.rows("SELECT * FROM publications ORDER BY episode, platform"):
        shown = "uploaded" if r["status"] == "published" else r["status"]  # it may still be private or a draft over there
        print(f"  {r['episode']} -> {r['platform']:<9} {shown:<10} {r['remote_id']}  {r['reason']}")
    return 0


def cmd_work(args) -> int:
    from . import autopilot

    return bool(autopilot.work())


def cmd_voicetest(args) -> int:
    from . import voicetest

    if args.reveal:
        for letter, name in voicetest.reveal(args.episode).items():
            print(f"{letter} = {name}")
    elif args.audition:
        for path in voicetest.audition(args.episode, args.audition):
            print(path.relative_to(paths.ROOT))
    else:
        print(f"Ready in {voicetest.make(args.episode, args.voices).relative_to(paths.ROOT)}. Start with score.md")
    return 0


def cmd_thumb(args) -> int:
    from .models import load_script
    from .overlay import thumbnail

    folder = paths.episode_dir(args.episode)
    text = args.text or load_script(folder).hook
    out = thumbnail(folder / "assets" / args.picture, text, folder / "renders" / f"{args.episode}-thumb.jpg", args.fiction)
    print(out.relative_to(paths.ROOT))
    return 0


def cmd_scenes(args) -> int:
    import yaml

    from . import book
    from .models import Source

    scenes = yaml.safe_load((paths.ROOT / "research" / "scenes.yaml").read_text(encoding="utf-8"))
    wrong = 0
    for s in sorted(scenes, key=lambda s: (s["new_cast"] - 2 * (s["drama"] + s["suspense"] + s["surprise"]), s["title"])):
        places = [Source(**source) for source in s["sources"]]
        bad = [p for p in places if not book.contains(p.parva, p.section, p.quote)]
        wrong += len(bad)
        total = s["drama"] + s["suspense"] + s["surprise"]
        print(f"{total:>2}/15  {s['title']}  ({', '.join(dict.fromkeys(p.ref for p in places))}){'  used in ' + s['used'] if 'used' in s else ''}")
        print(f"       {s['hook']}\n       {s['what_if']}  New character sheets: {s['new_cast']}")
        for p in bad:
            print(f"       WRONG QUOTE, not in {p.ref}: {p.quote}")
    print(f"{len(scenes)} scenes, " + (f"{wrong} quotes not found in the book" if wrong else "every quote found in the book"))
    return bool(wrong)


def cmd_book(args) -> int:
    from . import book

    if args.action == "index":
        print(f"{book.build_index()} sections indexed")
    elif args.action == "show":
        section = book.get(args.words[0], int(args.words[1]))
        print(f"{section.ref}\n\n{section.text}")
    else:
        for section in book.search(*args.words):
            print(f"{section.parva.title()} {section.number}  ({len(section.text.split())} words)")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="katha", description="Mahabharata scenes into labelled short films")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("check", help="check quotes, labels and continuity without rendering")
    p.add_argument("episode")
    p.set_defaults(run=cmd_check)

    p = sub.add_parser("prompts", help="show the exact request for every picture and clip")
    p.add_argument("episode")
    p.add_argument("--shot")
    p.add_argument("--json", action="store_true")
    p.set_defaults(run=cmd_prompts)

    p = sub.add_parser("render", help="make the video, then inspect it")
    p.add_argument("episode")
    p.add_argument("--voice", default="standin", help="a name from config/voices.yaml")
    p.add_argument("--lang", default="en")
    p.add_argument("--placeholders", action="store_true", help="draw free stand-in pictures for missing art")
    p.add_argument("--draft", action="store_true", help="faster, lower quality")
    p.add_argument("--workers", type=int, default=4, help="shots drawn at the same time")
    p.set_defaults(run=cmd_render)

    p = sub.add_parser("voicetest", help="make the blind A/B/C narrator test")
    p.add_argument("episode")
    p.add_argument("--voices", nargs="+", default=["mine", "stock", "mine-higgsfield"])
    p.add_argument("--audition", nargs="+", metavar="VOICE_ID", help="hear stock narrators read one line")
    p.add_argument("--reveal", action="store_true")
    p.set_defaults(run=cmd_voicetest)

    p = sub.add_parser("thumb", help="make a thumbnail from one of the episode's pictures")
    p.add_argument("episode")
    p.add_argument("picture")
    p.add_argument("--text")
    p.add_argument("--fiction", action="store_true")
    p.set_defaults(run=cmd_thumb)

    p = sub.add_parser("approve", help="approve a rendered episode that passed every check")
    p.add_argument("episode")
    p.add_argument("--edits", type=int, required=True, help="how many things you had to change (0 counts to the streak)")
    p.set_defaults(run=cmd_approve)

    p = sub.add_parser("publish", help="show what would be uploaded; sends nothing without --live")
    p.add_argument("episode")
    p.add_argument("--platform", choices=["youtube", "facebook"], required=True)
    p.add_argument("--live", action="store_true")
    p.set_defaults(run=cmd_publish)

    p = sub.add_parser("retry", help="put an episode back in line after fixing what stopped its upload")
    p.add_argument("episode")
    p.set_defaults(run=cmd_retry)

    p = sub.add_parser("login", help="sign in once to a platform and save the key in .env")
    p.add_argument("platform", choices=["youtube", "facebook"])
    p.set_defaults(run=cmd_login)

    p = sub.add_parser("spend", help="list spending, or record a job made by hand")
    p.add_argument("action", nargs="?", choices=["list", "add", "refund"], default="list")
    p.add_argument("--episode", default="ep001")
    p.add_argument("--shot", default="")
    p.add_argument("--item", default="")
    p.add_argument("--quantity", type=float, default=1)
    p.add_argument("--times", type=int, default=1)
    p.add_argument("--ref", default="")
    p.add_argument("--entry", type=int)
    p.set_defaults(run=cmd_spend)

    p = sub.add_parser("status", help="episodes, uploads and the approval streak")
    p.set_defaults(run=cmd_status)

    p = sub.add_parser("work", help="one pass of the unattended worker")
    p.set_defaults(run=cmd_work)

    p = sub.add_parser("scenes", help="the scene bank, ranked, with every quote checked")
    p.set_defaults(run=cmd_scenes)

    p = sub.add_parser("book", help="index, show or search the source text")
    p.add_argument("action", choices=["index", "show", "find"])
    p.add_argument("words", nargs="*")
    p.set_defaults(run=cmd_book)

    args = parser.parse_args(argv)
    paths.load_env()
    try:
        return int(args.run(args))
    except (ValueError, FileNotFoundError, RuntimeError, KeyError) as problem:
        print(f"stopped: {problem}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
