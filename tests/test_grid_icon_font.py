"""The self-hosted AG Grid icon font must match the one the package ships.

The page's CSP blocks the copy embedded in the package, so app/assets/ carries
its own. An upgrade that changes the icons must update that copy.
"""

import base64
import pathlib
import re

import dash_ag_grid

FONT = pathlib.Path(__file__).parent.parent / "app/assets/fonts/ag-grid-alpine-icons.woff2"


def test_icon_font_matches_the_installed_package():
    bundle = pathlib.Path(dash_ag_grid.__file__).parent / "async-community.js"
    embedded = re.search(
        r'font-family: "agGridAlpine";\s*src: url\(data:font/woff2;charset=utf-8;base64,'
        r"([A-Za-z0-9+/=]+)",
        bundle.read_text("utf-8"),
    )
    assert embedded, "dash-ag-grid no longer embeds the Alpine icon font this way"
    assert FONT.read_bytes() == base64.b64decode(embedded.group(1))
