from fasthtml.common import *


def test_fill_form_optgroup_issue():
    # Issue #982: options nested inside an Optgroup must be selectable.
    form = Form(Select(Optgroup(Option("Invoice 0007", value="0007", selected=True),
                                Option("طلب 0008", value="0008"),
                                label="Invoices"),
                      name="invoice"))
    filled = fill_form(form, {"invoice": "0008"})
    xml = to_xml(filled)
    assert '<option value="0007" selected' not in xml
    assert '<option value="0008" selected' in xml


def test_fill_form_optgroup_multiple():
    form = Form(Select(Optgroup(Option("A1", value="a1", selected=True),
                                Option("A2", value="a2"),
                                label="G1"),
                      Optgroup(Option("B1", value="b1"),
                                Option("B2", value="b2", selected=True),
                                label="G2"),
                      name="g"))
    filled = fill_form(form, {"g": "b1"})
    xml = to_xml(filled)
    assert '<option value="a1" selected' not in xml
    assert '<option value="a2" selected' not in xml
    assert '<option value="b1" selected' in xml
    assert '<option value="b2" selected' not in xml


def test_fill_form_select_direct():
    # Regression: options placed directly under Select still work.
    sel = Select(Option("x", value="x", selected=True),
                 Option("y", value="y"),
                 name="s")
    filled = fill_form(sel, {"s": "y"})
    xml = to_xml(filled)
    assert '<option value="x" selected' not in xml
    assert '<option value="y" selected' in xml


def test_fill_form_other_controls():
    frm = Form(Input(name="name", type="text"),
               Textarea("old", name="bio"),
               Input(name="agree", type="checkbox", value="yes"),
               Input(name="color", type="radio", value="red"),
               Input(name="color", type="radio", value="blue"))
    filled = fill_form(frm, {"name": "Bob", "bio": "hi",
                             "agree": ["yes"], "color": "blue"})
    xml = to_xml(filled)
    assert 'value="Bob"' in xml
    assert '<textarea name="bio">hi</textarea>' in xml
    assert 'checked' in xml
    assert '<input name="color" type="radio" value="blue" checked' in xml
