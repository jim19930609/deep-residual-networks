#!/usr/bin/env python3
"""Generate synthetic equirectangular-style panorama videos in Y4M format.

No third-party dependencies are required.
"""

from __future__ import annotations

import argparse
import math
from pathlib import Path


def clamp(value: int) -> int:
    return 0 if value < 0 else 255 if value > 255 else value


def build_static_frame(width: int, height: int, phase: float) -> tuple[bytes, bytes, bytes]:
    y_plane = bytearray(width * height)
    half_w = width // 2
    half_h = height // 2
    u_plane = bytearray(half_w * half_h)
    v_plane = bytearray(half_w * half_h)

    for y in range(height):
        lat = math.pi * (y / height - 0.5)
        for x in range(width):
            lon = 2.0 * math.pi * (x / width)
            signal = 120 + 60 * math.sin(lon * 2.0 + phase) + 40 * math.cos(lat * 3.0 - phase)
            y_plane[y * width + x] = clamp(int(signal))

    for y in range(half_h):
        lat = math.pi * (y / half_h - 0.5)
        for x in range(half_w):
            lon = 2.0 * math.pi * (x / half_w)
            idx = y * half_w + x
            u_plane[idx] = clamp(int(128 + 35 * math.sin(lon * 2.8 + phase) + 20 * math.cos(lat * 2.5)))
            v_plane[idx] = clamp(int(128 + 35 * math.cos(lon * 2.3 - phase) + 20 * math.sin(lat * 4.0 + phase)))

    return bytes(y_plane), bytes(u_plane), bytes(v_plane)


def write_y4m_video(output_path: Path, width: int, height: int, fps: int, seconds: int, phase: float) -> None:
    total_frames = fps * seconds
    output_path.parent.mkdir(parents=True, exist_ok=True)

    header = f"YUV4MPEG2 W{width} H{height} F{fps}:1 Ip A1:1 C420jpeg\n".encode("ascii")
    y_plane, u_plane, v_plane = build_static_frame(width, height, phase)

    with output_path.open("wb") as f:
        f.write(header)
        for _ in range(total_frames):
            f.write(b"FRAME\n")
            f.write(y_plane)
            f.write(u_plane)
            f.write(v_plane)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate two synthetic panorama Y4M videos (>=3 min each).")
    parser.add_argument("--out-dir", default="generated_videos", help="Output directory.")
    parser.add_argument("--width", type=int, default=384, help="Frame width (2:1 recommended).")
    parser.add_argument("--height", type=int, default=192, help="Frame height.")
    parser.add_argument("--fps", type=int, default=6, help="Frames per second.")
    parser.add_argument("--seconds", type=int, default=180, help="Duration for each video in seconds.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    out_dir = Path(args.out_dir)

    write_y4m_video(
        output_path=out_dir / "panorama_synth_a_180s.y4m",
        width=args.width,
        height=args.height,
        fps=args.fps,
        seconds=args.seconds,
        phase=0.0,
    )
    write_y4m_video(
        output_path=out_dir / "panorama_synth_b_180s.y4m",
        width=args.width,
        height=args.height,
        fps=args.fps,
        seconds=args.seconds,
        phase=1.4,
    )

    print("Generated:")
    print(f"- {out_dir / 'panorama_synth_a_180s.y4m'}")
    print(f"- {out_dir / 'panorama_synth_b_180s.y4m'}")


if __name__ == "__main__":
    main()
