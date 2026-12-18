from odoo import SUPERUSER_ID, api


def migrate(cr, version):
    """Fill the text of the answers saved without it: scale answers and the
    number 0. Marked for recomputation, so that they are written in batches."""
    env = api.Environment(cr, SUPERUSER_ID, {})
    lines = env["survey.user_input.line"].search(
        [("answer_type", "in", ("scale", "numerical_box"))]
    )
    env.add_to_compute(lines._fields["string_answer"], lines)
    lines._recompute_recordset(["string_answer"])
