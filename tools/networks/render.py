"""Render the operating networks without constructing or solving a model."""

import argparse
import json
import math
import re
from dataclasses import dataclass
from html import escape
from pathlib import Path

import matplotlib as mpl
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from matplotlib.font_manager import FontProperties
from matplotlib.patches import FancyArrowPatch, Rectangle

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
DPI = 96
LAYOUT = json.loads((ROOT / "energy.json").read_text())
STYLE = json.loads((ASSETS / "encodings.json").read_text())
INK = STYLE["palette"]["ink"]
FONTS = {
    key: FontProperties(fname=ASSETS / "fonts" / f"lmroman10-{key}.otf")
    for key in ("regular", "bold")
}


def check_view(scene):
    """Check that the complete view retains every operation, edge and boundary."""
    view = scene["view"]
    if scene["layout"] != LAYOUT["family"]:
        raise ValueError(scene["layout"])
    for label, master in (("nodes", "operations"), ("edges", "edges")):
        if sorted(view[label]) != sorted(scene[master]):
            raise ValueError(label)
    boundary = [
        edge[end]
        for edge in scene["edges"].values()
        for end in ("from", "to")
        if edge[end].startswith("site.")
    ]
    if sorted(view["boundary"]) != sorted(boundary):
        raise ValueError(boundary)


@dataclass(frozen=True, kw_only=True)
class _TextStyle:
    """Typography and background options accepted by network labels."""

    size: float = 12
    bold: bool = False
    clear: bool = False
    align: str = "center"
    accent: bool = False


class Drawing:
    """One fixed projection of a network in color or black ink."""

    def __init__(self, frame, monochrome):
        """Set up the drawing canvas and boundaries in the frame's coordinates."""
        x, y, width, height = frame["viewport"]
        self.figure = Figure(figsize=(width / DPI, height / DPI), dpi=DPI)
        FigureCanvasAgg(self.figure)
        self.axes = self.figure.add_axes(
            [0, 0, 1, 1],
            xlim=(x, x + width),
            ylim=(y + height, y),
        )
        self.axes.set_axis_off()
        self.monochrome = monochrome
        self.frame = frame
        self.axes.add_patch(
            Rectangle(
                frame["site"][:2],
                *frame["site"][2:],
                fill=False,
                lw=0.85,
                ec=STYLE["palette"]["muted"],
                ls=(0, (5, 4)),
                zorder=0,
            ),
        )

    def text(self, at, label, **options):
        """Use a white clearing only where the text overlays a pattern."""
        style = _TextStyle(**options)
        box = {"boxstyle": "square,pad=0.12", "facecolor": "white", "edgecolor": "none"}
        self.axes.text(
            *at,
            label,
            ha=style.align,
            va="center",
            fontsize=style.size,
            color=STYLE["palette"]["title"]
            if style.accent and not self.monochrome
            else INK,
            fontproperties=FONTS["bold" if style.bold else "regular"],
            zorder=9,
            linespacing=1.05,
            bbox=box if style.clear else None,
        )

    def pattern(self, box, name):
        pattern = STYLE["patterns"][name]
        color = INK if self.monochrome else STYLE["palette"][pattern["color"]]
        self.axes.add_patch(
            Rectangle(
                box[:2],
                *box[2:],
                fc="white",
                ec=color,
                hatch=pattern["hatch"],
                lw=0,
            ),
        )
        self.axes.add_patch(
            Rectangle(box[:2], *box[2:], fill=False, ec=INK, lw=0.95, zorder=3),
        )

    def node(self, node, label):
        self.pattern(node["box"], node["pattern"])
        self.text(node["at"], label, size=13, bold=True, clear=True)
        if "cells" in node:
            # Arrows inside the storage strip use the same ports as the source record.
            x, y, width, height = node["box"]
            top = node["strip_y"]
            self.axes.add_patch(
                Rectangle(
                    (x, top),
                    width,
                    y + height - top,
                    fc="white",
                    ec=INK,
                    lw=0.9,
                    zorder=3,
                ),
            )
            for cell in node["cells"].values():
                self.text(cell["at"], cell["label"], size=11)

    def route(self, points, family, *, directed=True, junction=False):
        """Place the arrow on the last segment, keeping bends orthogonal."""
        line = STYLE["lines"][family]
        color = INK if self.monochrome else line["color"]
        style = (0, tuple(line["dash"])) if line["dash"] else "-"
        self.axes.plot(
            *zip(*points, strict=True),
            color=color,
            ls=style,
            lw=1.15,
            solid_capstyle="butt",
            zorder=4,
        )
        if directed:
            a, b = points[-2:]
            if junction:
                b = [
                    end + (prev - end) * 5 / math.dist(a, b)
                    for prev, end in zip(a, b, strict=True)
                ]
            fraction = min(1, 8 / math.dist(a, b))
            start = [
                end + fraction * (prev - end) for prev, end in zip(a, b, strict=True)
            ]
            self.axes.add_patch(
                FancyArrowPatch(
                    start,
                    b,
                    arrowstyle="-|>",
                    mutation_scale=11,
                    lw=1,
                    color=color,
                    shrinkA=0,
                    shrinkB=0,
                    zorder=5,
                ),
            )

    def connect(self, scene):
        ports = LAYOUT["ports"]
        view = scene["view"]
        for name in view["rails"]:
            points = [ports[p] for p in LAYOUT["rails"][name]]
            self.route(points, scene["resources"][name]["family"], directed=False)
        for key in view["edges"]:
            edge = scene["edges"][key]
            via = LAYOUT["bends"].get(key, [])
            points = [ports[edge["from"]], *via, ports[edge["to"]]]
            self.route(
                points,
                scene["resources"][edge["resource"]]["family"],
                directed=key not in view.get("joined", []),
                junction=edge["to"] in view["junctions"],
            )
        for port in view["junctions"]:
            self.axes.plot(*ports[port], "o", ms=3, color=INK, zorder=6)

    def key(self, name):
        key = LAYOUT["keys"][name]
        x, offset = self.frame.get("key_at", {}).get(name, key["at"])
        y = self.frame["keys_y"] + offset
        if name in STYLE["patterns"]:
            self.pattern([x, y - 9, 32, 18], name)
            default = STYLE["patterns"][name]["label"]
        else:
            self.route([(x, y), (x + 32, y)], name)
            default = STYLE["lines"][name]["label"]
        self.text((x + 42, y), key.get("label", default), size=11.5, align="left")

    def draw(self, scene):
        view = scene["view"]
        for key in view["nodes"]:
            node = LAYOUT["nodes"][key]
            label = scene.get("node_labels", {}).get(key, node["label"])
            self.node(node, label)
        self.connect(scene)
        for name in view["annotations"]:
            self.text(**LAYOUT["annotations"][name])
        for name in view["keys"]:
            self.key(name)
        self.figure.canvas.draw()
        for label in self.axes.texts:
            if not all(
                self.figure.bbox.contains(*point)
                for point in label.get_window_extent().get_points()
            ):
                raise ValueError(label.get_text())


def finish_svg(path, alt):
    """Expose the description to screen readers and keep each vector path on one line."""
    data = path.read_text().replace(
        "</title>",
        f"</title>\n <desc>{escape(alt, quote=False)}</desc>",
        1,
    )
    data = re.sub(
        r'<path d="([^"]+)"',
        lambda match: '<path d="' + " ".join(match[1].split()) + '"',
        data,
    )
    path.write_text("".join(line.rstrip() + "\n" for line in data.splitlines()))


def render(path, args):
    scene = json.loads(path.read_text())
    check_view(scene)
    frame = scene["view"]["comparison_frame" if args.compare else "frame"]
    out = args.output / path.stem
    out.mkdir(parents=True, exist_ok=True)
    stem = "comparison" if args.compare else scene["view"]["name"]
    for edition in ("color", "bw"):
        drawing = Drawing(LAYOUT["frames"][frame], edition == "bw")
        drawing.draw(scene)
        for fmt in args.formats:
            metadata = {"Title": scene["title"]}
            if fmt == "pdf":
                metadata.update(CreationDate=None, Subject=scene["alt"])
            elif fmt == "svg":
                metadata.update(Date=None, Description=scene["alt"])
            else:
                metadata.update(Description=scene["alt"])
            target = out / f"{stem}-{edition}.{fmt}"
            drawing.figure.savefig(
                target,
                facecolor="white",
                metadata=metadata,
                dpi=2 * DPI,
            )
            if fmt == "svg":
                finish_svg(target, scene["alt"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument(
        "--formats",
        nargs="+",
        choices=("svg", "pdf", "png"),
        default=["svg"],
    )
    parser.add_argument(
        "--compare",
        action="store_true",
        help="Keep the same viewport for all cases.",
    )
    args = parser.parse_args()
    with mpl.rc_context(
        {
            "hatch.linewidth": 0.65,
            "mathtext.fontset": "cm",
            "text.usetex": False,
            "svg.fonttype": "path",
            "svg.hashsalt": "energy",
            "pdf.fonttype": 3,
        },
    ):
        for path in sorted((ROOT / "scenes").glob("*.json")):
            render(path, args)


if __name__ == "__main__":
    main()
