"""CLI entry point for the ad script factory."""

import argparse
import json
import sys

from .compliance import check_script
from .generator import expand_stem, generate_stems
from .models import AdFormat, AdScript, ProductLine

PRODUCTS = ["auto", "medicare", "final_expense", "aca"]
FORMATS = ["yapper", "yapper10", "yapper_ten_beat", "podcast", "drama", "reaction"]


# ── pretty helpers ────────────────────────────────────────────────────────────

def _hr(char: str = "─", width: int = 70) -> str:
    return char * width


def _print_stems(stems):
    print(_hr())
    print(f"  {'#':>2}  Hook")
    print(_hr())
    for s in stems:
        text = s.text
        if len(text) > 90:
            text = text[:87] + "..."
        print(f"  {s.index:>2}. {text}")
        if s.life_force_driver:
            print(f"       LF8: {s.life_force_driver}", end="")
            if s.means_end_bridge:
                print(f"  |  {s.means_end_bridge}", end="")
            print()
        if s.inertia:
            print(f"       Inertia: {s.inertia}")
    print(_hr())


def _select_indices(stems, arg_select: str | None) -> list[int]:
    """Parse user selection string or prompt interactively."""
    max_idx = max(s.index for s in stems)

    if arg_select:
        raw = arg_select
    else:
        print("\nEnter hook numbers to expand (e.g. 1,3,7  or  1-5  or  all):")
        raw = input("> ").strip()

    if raw.lower() == "all":
        return [s.index for s in stems]

    selected: list[int] = []
    for part in raw.split(","):
        part = part.strip()
        if "-" in part:
            start, end = part.split("-", 1)
            selected.extend(range(int(start), int(end) + 1))
        elif part.isdigit():
            selected.append(int(part))

    # Clamp to valid range
    valid = {s.index for s in stems}
    bad = [i for i in selected if i not in valid]
    if bad:
        print(f"Warning: indices not in list ignored: {bad}", file=sys.stderr)
    return [i for i in selected if i in valid]


def _run_compliance(product: str, script: AdScript) -> bool:
    violations = check_script(
        product, script.hook, script.body, script.cta, script.visual_notes,
        stem=script.stem,
    )
    if violations:
        print(f"\n  ⚠  COMPLIANCE VIOLATIONS ({len(violations)}):", file=sys.stderr)
        for v in violations:
            print(f"     [{v.field}] \"{v.phrase}\" — {v.reason}", file=sys.stderr)
        return False
    return True


# ── subcommands ───────────────────────────────────────────────────────────────

def cmd_generate(args):
    """Full interactive flow: stems → select → expand → output."""
    product: str = args.product
    format_: str = args.format
    n: int = args.num_stems

    print(f"\nGenerating {n} stem hooks for [{product.upper()}] × [{format_.upper()}] ...")
    stems = generate_stems(product, format_, n)
    _print_stems(stems)

    indices = _select_indices(stems, args.select)
    if not indices:
        print("No hooks selected. Exiting.")
        return

    stem_map = {s.index: s for s in stems}
    scripts: list[dict] = []

    for idx in indices:
        stem = stem_map[idx]
        print(f"\nExpanding hook #{idx} ...", end=" ", flush=True)
        try:
            script = expand_stem(
                product, format_, stem.text,
                life_force_driver=stem.life_force_driver,
                means_end_bridge=stem.means_end_bridge,
                inertia=stem.inertia,
            )
        except Exception as e:
            print(f"FAILED — {e}", file=sys.stderr)
            continue
        print("done")

        compliant = _run_compliance(product, script)
        entry = script.to_dict()
        entry["compliant"] = compliant
        scripts.append(entry)

    output = json.dumps(scripts if len(scripts) > 1 else scripts[0], indent=2)

    if args.output:
        with open(args.output, "w") as f:
            f.write(output)
        print(f"\nSaved to {args.output}")
    else:
        print("\n" + _hr("="))
        print(output)


def cmd_stems(args):
    """Generate and print stems only (no expansion)."""
    stems = generate_stems(args.product, args.format, args.num_stems)
    _print_stems(stems)
    if args.output:
        data = [s.to_dict() for s in stems]
        with open(args.output, "w") as f:
            json.dump(data, f, indent=2)
        print(f"Saved to {args.output}")


def cmd_expand(args):
    """Expand a single stem hook from stdin, --stem text, or --stem-index."""
    psych: dict = {}
    if args.stem_index is not None:
        if args.stems_file:
            with open(args.stems_file) as f:
                data = json.load(f)
            stem_obj_map = {s["index"]: s for s in data}
        else:
            print(f"Generating stems to find index #{args.stem_index} ...")
            stems = generate_stems(args.product, args.format)
            stem_obj_map = {s.index: s.to_dict() for s in stems}
        if args.stem_index not in stem_obj_map:
            print(f"Error: index {args.stem_index} not found (available: {sorted(stem_obj_map)}).", file=sys.stderr)
            sys.exit(1)
        raw_stem = stem_obj_map[args.stem_index]
        stem_text = raw_stem.get("text", raw_stem.get("stem", ""))
        psych = {
            "life_force_driver": raw_stem.get("life_force_driver", ""),
            "means_end_bridge": raw_stem.get("means_end_bridge", ""),
            "inertia": raw_stem.get("inertia", ""),
        }
        print(f"Stem: {stem_text}\n")
    elif args.stem:
        stem_text = args.stem
    else:
        print("Paste stem hook text (then Enter):")
        stem_text = input("> ").strip()

    if not stem_text:
        print("No stem text provided.", file=sys.stderr)
        sys.exit(1)

    script = expand_stem(args.product, args.format, stem_text, **psych)
    compliant = _run_compliance(args.product, script)
    entry = script.to_dict()
    entry["compliant"] = compliant
    output = json.dumps(entry, indent=2)

    if args.output:
        with open(args.output, "w") as f:
            f.write(output)
        print(f"Saved to {args.output}")
    else:
        print(output)


def cmd_check(args):
    """Run compliance check on a JSON script file."""
    with open(args.file) as f:
        data = json.load(f)

    # Accept single dict or list
    scripts = data if isinstance(data, list) else [data]
    any_violation = False

    for i, s in enumerate(scripts, 1):
        violations = check_script(
            args.product,
            s.get("hook", ""),
            s.get("body", ""),
            s.get("cta", ""),
            s.get("visual_notes", ""),
            stem=s.get("meta", {}).get("stem", ""),
        )
        if violations:
            any_violation = True
            print(f"\nScript #{i} — {len(violations)} violation(s):")
            for v in violations:
                print(f"  [{v.field}] \"{v.phrase}\" — {v.reason}")
        else:
            print(f"Script #{i} — PASS")

    sys.exit(1 if any_violation else 0)


# ── main ──────────────────────────────────────────────────────────────────────

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ad-scripts",
        description="AI-powered ad script generator for insurance verticals",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    # Shared parent for product/format args
    parent = argparse.ArgumentParser(add_help=False)
    parent.add_argument(
        "-p", "--product",
        choices=PRODUCTS,
        required=True,
        metavar="PRODUCT",
        help=f"Product line: {', '.join(PRODUCTS)}",
    )
    parent.add_argument(
        "-f", "--format",
        dest="format",
        choices=FORMATS,
        required=True,
        metavar="FORMAT",
        help=f"Ad format: {', '.join(FORMATS)}",
    )
    parent.add_argument("-o", "--output", metavar="FILE", help="Save JSON output to file")

    # generate
    p_gen = sub.add_parser("generate", parents=[parent], help="Interactive: stems → select → expand")
    p_gen.add_argument("-n", "--num-stems", "--count", type=int, default=20, metavar="N", help="Number of stems to generate (default 20)")
    p_gen.add_argument("-s", "--select", metavar="INDICES", help="Pre-select hooks e.g. '1,3,5' or '1-5' or 'all' (skips prompt)")
    p_gen.set_defaults(func=cmd_generate)

    # stems
    p_stems = sub.add_parser("stems", parents=[parent], help="Generate stem hooks only")
    p_stems.add_argument("-n", "--num-stems", "--count", type=int, default=20, metavar="N")
    p_stems.set_defaults(func=cmd_stems)

    # expand
    p_exp = sub.add_parser("expand", parents=[parent], help="Expand a single stem hook into a full script")
    p_exp.add_argument("--stem", metavar="TEXT", help="Stem hook text (or omit to enter interactively)")
    p_exp.add_argument("--stem-index", type=int, metavar="N", help="Expand the Nth stem (from --stems-file or a fresh generation)")
    p_exp.add_argument("--stems-file", metavar="FILE", help="JSON file saved by 'stems -o' to pick --stem-index from")
    p_exp.set_defaults(func=cmd_expand)

    # check
    p_check = sub.add_parser("check", help="Run compliance check on a JSON script file")
    p_check.add_argument("file", metavar="FILE", help="JSON file with script(s)")
    p_check.add_argument(
        "-p", "--product",
        choices=PRODUCTS,
        required=True,
        metavar="PRODUCT",
    )
    p_check.set_defaults(func=cmd_check)

    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()
    try:
        args.func(args)
    except KeyboardInterrupt:
        print("\nInterrupted.")
        sys.exit(0)
    except EnvironmentError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
