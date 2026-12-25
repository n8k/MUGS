"""IEEE-style reference entries for the web page's numbered sources."""

from mugs import bibliography as b, catalogue

ARTICLE = """@article{x2002,
  title = {Design of a 1.5-{{MW}} Gun with {{{\\emph{Q}}}}},
  author = {Anderson, J.P. and Korbly, S.E. and Temkin, R.J.},
  year = 2002, month = dec,
  journal = {IEEE Transactions on Plasma Science},
  volume = {30}, number = {6}, pages = {2117--2123},
  doi = {10.1109/TPS.2002.806639},
  mugs_note = {not shown}, mugs_status = {fulltext}
}"""


def test_parse_and_format_an_article(monkeypatch):
    monkeypatch.setattr(b, "entries", lambda: b.parse(ARTICLE))
    assert b.ieee("x2002") == (
        "J. P. Anderson, S. E. Korbly, and R. J. Temkin, “Design of a 1.5-MW Gun with Q,” "
        "<i>IEEE Transactions on Plasma Science</i>, vol. 30, no. 6, pp. 2117–2123, Dec. 2002. "
        'doi: <a href="https://doi.org/10.1109/TPS.2002.806639">10.1109/TPS.2002.806639</a>.')
    assert b.ieee("unknown") == "unknown"


def test_author_lists():
    assert b.authors("Borie, E.") == "E. Borie"
    assert b.authors("Birdsall, Charles K. and Langdon, A. Bruce") == "C. K. Birdsall and A. B. Langdon"
    assert b.authors(" and ".join(f"N{i}, A." for i in range(7))) == "A. N0 et al."
    assert b.authors("Dammertz, G. and others") == "G. Dammertz et al."
    assert b.plain(r"Rze{\'s}nicki and Pagonakis, I. {\relax Gr}.") == "Rześnicki and Pagonakis, I. Gr."


def test_every_catalogue_citation_formats_without_tex():
    keys = {k for e in catalogue.entries().values() for v in e.get("cite", {}).values()
            for k in b.split_keys(v)}
    assert keys and keys <= set(b.entries())
    for k in keys:
        text = b.ieee(k)
        assert not any(c in text for c in "{}\\$"), (k, text)
        assert b.entries()[k].get("title") and "“" in text or "<i>" in text, k


def test_citations_number_once_per_page():
    c = b.Citations()
    assert c.number("choi2006v2005") == 1 and c.number("anderson2004psfc") == 2
    text = c.link("1.4 (anderson2004psfc; choi2006v2005): R20 <x>")
    assert text == ('1.4 (<a class="ref" href="#ref-2">[2]</a>, <a class="ref" href="#ref-1">[1]</a>)'
                    ": R20 &lt;x&gt;")
    assert [s["n"] for s in c.sources({"choi2006v2005", "anderson2004psfc"})] == [1, 2]
