#!/usr/bin/env python3
"""Machine-shop unit conversions: length, cutting speed, feed rate."""

from __future__ import annotations

import argparse
import math
import sys

INCH_TO_MM = 25.4  # exact by definition


def mm_to_inch(mm: float) -> float:
    return mm / INCH_TO_MM


def inch_to_mm(inch: float) -> float:
    return inch * INCH_TO_MM


def rpm_from_sfm(sfm: float, diameter_inch: float) -> float:
    """RPM = (SFM * 12) / (pi * D_inch)."""
    if diameter_inch <= 0:
        raise ValueError("diameter must be positive")
    return (sfm * 12.0) / (math.pi * diameter_inch)


def sfm_from_rpm(rpm: float, diameter_inch: float) -> float:
    """SFM = (RPM * pi * D_inch) / 12."""
    if diameter_inch <= 0:
        raise ValueError("diameter must be positive")
    return (rpm * math.pi * diameter_inch) / 12.0


def rpm_from_m_per_min(m_per_min: float, diameter_mm: float) -> float:
    """RPM = (Vc_m_per_min * 1000) / (pi * D_mm)."""
    if diameter_mm <= 0:
        raise ValueError("diameter must be positive")
    return (m_per_min * 1000.0) / (math.pi * diameter_mm)


def m_per_min_from_rpm(rpm: float, diameter_mm: float) -> float:
    """Vc (m/min) = (RPM * pi * D_mm) / 1000."""
    if diameter_mm <= 0:
        raise ValueError("diameter must be positive")
    return (rpm * math.pi * diameter_mm) / 1000.0


def feed_rate(feed_per_tooth: float, teeth: int, rpm: float) -> float:
    """Feed rate = fz * z * n (same length unit as fz, per minute)."""
    if teeth <= 0:
        raise ValueError("teeth must be a positive integer")
    if rpm < 0:
        raise ValueError("rpm must be non-negative")
    return feed_per_tooth * teeth * rpm


def _fmt(x: float) -> str:
    return f"{x:.6g}"


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="shop-unit-calc",
        description="Machine-shop unit conversions (mm/inch, SFM/RPM, feed).",
    )
    sub = p.add_subparsers(dest="cmd", required=True)

    length = sub.add_parser("length", help="Convert mm <-> inch")
    length.add_argument("--mm", type=float, help="Value in millimetres")
    length.add_argument("--inch", type=float, help="Value in inches")

    speed = sub.add_parser("speed", help="Convert cutting speed <-> RPM")
    speed.add_argument("--sfm", type=float, help="Surface feet per minute")
    speed.add_argument("--m-per-min", type=float, dest="m_per_min", help="m/min")
    speed.add_argument("--rpm", type=float, help="Spindle RPM")
    speed.add_argument(
        "--diameter-inch",
        type=float,
        dest="diameter_inch",
        help="Tool/work diameter in inches (for SFM)",
    )
    speed.add_argument(
        "--diameter-mm",
        type=float,
        dest="diameter_mm",
        help="Tool/work diameter in mm (for m/min)",
    )

    feed = sub.add_parser("feed", help="Feed rate from fz, teeth, RPM")
    feed.add_argument("--fz", type=float, required=True, help="Feed per tooth")
    feed.add_argument("--teeth", type=int, required=True, help="Number of teeth")
    feed.add_argument("--rpm", type=float, required=True, help="Spindle RPM")
    feed.add_argument(
        "--unit",
        choices=("mm", "inch"),
        default="mm",
        help="Unit of fz / output feed (default: mm -> mm/min)",
    )

    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        if args.cmd == "length":
            if (args.mm is None) == (args.inch is None):
                parser.error("length: provide exactly one of --mm or --inch")
            if args.mm is not None:
                print(f"{_fmt(args.mm)} mm = {_fmt(mm_to_inch(args.mm))} inch")
            else:
                print(f"{_fmt(args.inch)} inch = {_fmt(inch_to_mm(args.inch))} mm")

        elif args.cmd == "speed":
            given = sum(
                x is not None for x in (args.sfm, args.m_per_min, args.rpm)
            )
            if given != 1:
                parser.error("speed: provide exactly one of --sfm, --m-per-min, --rpm")

            if args.sfm is not None:
                if args.diameter_inch is None:
                    parser.error("--sfm requires --diameter-inch")
                rpm = rpm_from_sfm(args.sfm, args.diameter_inch)
                print(
                    f"SFM={_fmt(args.sfm)}, D={_fmt(args.diameter_inch)} in "
                    f"-> RPM={_fmt(rpm)}"
                )
            elif args.m_per_min is not None:
                if args.diameter_mm is None:
                    parser.error("--m-per-min requires --diameter-mm")
                rpm = rpm_from_m_per_min(args.m_per_min, args.diameter_mm)
                print(
                    f"Vc={_fmt(args.m_per_min)} m/min, D={_fmt(args.diameter_mm)} mm "
                    f"-> RPM={_fmt(rpm)}"
                )
            else:  # rpm given
                if args.diameter_inch is not None:
                    sfm = sfm_from_rpm(args.rpm, args.diameter_inch)
                    print(
                        f"RPM={_fmt(args.rpm)}, D={_fmt(args.diameter_inch)} in "
                        f"-> SFM={_fmt(sfm)}"
                    )
                elif args.diameter_mm is not None:
                    vc = m_per_min_from_rpm(args.rpm, args.diameter_mm)
                    print(
                        f"RPM={_fmt(args.rpm)}, D={_fmt(args.diameter_mm)} mm "
                        f"-> Vc={_fmt(vc)} m/min"
                    )
                else:
                    parser.error(
                        "--rpm requires --diameter-inch (for SFM) "
                        "or --diameter-mm (for m/min)"
                    )

        elif args.cmd == "feed":
            fr = feed_rate(args.fz, args.teeth, args.rpm)
            unit = "mm/min" if args.unit == "mm" else "ipm"
            print(
                f"fz={_fmt(args.fz)} {args.unit}/tooth, z={args.teeth}, "
                f"n={_fmt(args.rpm)} -> feed={_fmt(fr)} {unit}"
            )
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
