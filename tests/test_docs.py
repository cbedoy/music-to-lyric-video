"""Las imágenes y los enlaces locales del README y de docs/ existen."""
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent
PAGES = [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]


@pytest.mark.parametrize("page", PAGES, ids=lambda p: p.name)
def test_local_links_exist(page):
    links = re.findall(r"\]\(([^)\s#]+)", page.read_text())
    assert not [x for x in links if "://" not in x and not (page.parent / x).exists()]
