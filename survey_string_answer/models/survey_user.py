##############################################################################
#
#    Author: Futural Oy
#    Copyright 2022- Futural Oy (https://futural.fi)
#
#    This program is free software: you can redistribute it and/or modify
#    it under the terms of the GNU Affero General Public License as
#    published by the Free Software Foundation, either version 3 of the
#    License, or (at your option) any later version.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
#    GNU Affero General Public License for more details.
#
#    You should have received a copy of the GNU Affero General Public License
#    along with this program. If not, see http://www.gnu.org/licenses/agpl.html
#
##############################################################################

from odoo import api, fields, models
from odoo.tools import format_date, format_datetime


class SurveyUserInputLine(models.Model):
    _inherit = "survey.user_input.line"

    string_answer = fields.Char(
        string="Answer", readonly=True, store=True, compute="_compute_string_answer"
    )

    @api.depends(
        "answer_type",
        "value_char_box",
        "value_numerical_box",
        "value_scale",
        "value_date",
        "value_datetime",
        "value_text_box",
        "suggested_answer_id",
        "matrix_row_id",
    )
    def _compute_string_answer(self):
        for line in self:
            line.string_answer = line._get_string_answer()

    def _get_string_answer(self):
        """The answer of the line as text; a skipped line has none."""
        self.ensure_one()
        if self.answer_type in ("char_box", "text_box"):
            return self[f"value_{self.answer_type}"] or False
        if self.answer_type == "numerical_box":
            # 0 is an answer, and a whole number is shown without decimals
            value = self.value_numerical_box
            return str(int(value)) if value.is_integer() else str(value)
        if self.answer_type == "scale":
            return str(self.value_scale)
        if self.answer_type == "date" and self.value_date:
            return format_date(self.env, self.value_date)
        if self.answer_type == "datetime" and self.value_datetime:
            return format_datetime(self.env, self.value_datetime)
        if self.answer_type == "suggestion":
            return self.suggested_answer_id.value or False
        return False
