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

from collections import defaultdict
from datetime import date, datetime

from odoo import fields, models

# Question types whose text lines are comments: survey saves the comment of a
# choice or matrix question as a char_box line (survey_user_input.py:375-382)
CHOICE_TYPES = ("simple_choice", "multiple_choice", "matrix")
VALUE_TYPES = ("char_box", "text_box", "numerical_box", "date", "scale")
HEADER_ROWS = 2


class SurveyUserInputXlsx(models.AbstractModel):
    _name = "report.survey_user_input_report_xlsx.user_input_report_xlsx"
    _inherit = "report.report_xlsx.abstract"
    _description = "Survey User Input Report XLSX"

    # Rows and columns: extension points of reports with other rows

    def _get_report_rows(self, records):
        """The rows of the report: (record, its survey answers).

        :param records: the records the report is printed for
        :return: list of (record, survey.user_input) pairs
        """
        return [(user_input, user_input) for user_input in records]

    def _get_record_columns(self):
        """The columns before the answers: (title, width, value of a record).

        :return: list of (str, int, callable) tuples
        """
        return [
            (self.env._("Survey"), 30, lambda answer: answer.survey_id.title),
            (
                self.env._("Respondent"),
                25,
                lambda answer: answer.partner_id.name or answer.nickname or "",
            ),
            (self.env._("Email"), 30, lambda answer: answer.email or ""),
            (
                self.env._("Created on"),
                17,
                lambda answer: self._to_local(answer.create_date),
            ),
            (
                self.env._("Status"),
                14,
                lambda answer: answer._fields["state"].convert_to_export(
                    answer.state, answer
                ),
            ),
            (
                self.env._("Test entry"),
                12,
                lambda answer: self.env._("Yes") if answer.test_entry else "",
            ),
        ]

    def _get_frozen_column_count(self):
        """The columns that stay visible when scrolling to the answers."""
        return 2

    def _get_sheet_name(self):
        return self.env._("Survey Answers")

    def _get_answer_columns(self, surveys):
        """The answer columns of the surveys, in the order of their questions.

        A matrix gets a column per row and a question with comments a column
        for the comment, so that each cell holds one answer.

        :return: list of (survey, title, width, key) tuples, the key being
            (question id, matrix row id, comment)
        """
        columns = []
        for survey in surveys:
            for question in survey.question_ids:
                if question.question_type == "matrix":
                    columns += [
                        (
                            survey,
                            f"{question.title}: {row.value}",
                            20,
                            (question.id, row.id, False),
                        )
                        for row in question.matrix_row_ids
                    ]
                else:
                    width = 45 if question.question_type == "text_box" else 22
                    columns.append(
                        (survey, question.title, width, (question.id, False, False))
                    )
                if question.question_type in CHOICE_TYPES and question.comments_allowed:
                    columns.append(
                        (
                            survey,
                            f"{question.title}: {self.env._('comment')}",
                            30,
                            (question.id, False, True),
                        )
                    )
        return columns

    # Values

    def _to_local(self, value):
        """A UTC datetime in the user's timezone, as Excel has no timezones."""
        if not value:
            return ""
        return fields.Datetime.context_timestamp(self, value).replace(tzinfo=None)

    def _get_answer_lines(self, user_inputs):
        """The answered lines of each survey answer, keyed as the columns.

        :return: {user_input id: {(question id, matrix row id, comment): lines}}
        """
        lines_by_answer = defaultdict(lambda: defaultdict(list))
        for line in user_inputs.user_input_line_ids:
            if line.skipped:
                continue
            comment = (
                line.question_id.question_type in CHOICE_TYPES
                and line.answer_type == "char_box"
            )
            key = (line.question_id.id, not comment and line.matrix_row_id.id, comment)
            lines_by_answer[line.user_input_id.id][key].append(line)
        return lines_by_answer

    def _get_line_value(self, line):
        """The value of an answer line, typed for its Excel cell."""
        if line.answer_type == "suggestion":
            return line.suggested_answer_id.value
        if line.answer_type == "datetime":
            return self._to_local(line.value_datetime)
        if line.answer_type in VALUE_TYPES:
            value = line[f"value_{line.answer_type}"]
            return "" if value is False else value
        return ""

    def _get_cell_value(self, lines):
        """One value as such; several, as of a multiple choice, as text."""
        values = [self._get_line_value(line) for line in lines]
        if len(values) == 1:
            return values[0]
        return ", ".join(self._format_text(value) for value in values if value != "")

    def _format_text(self, value):
        """A value as shown in a cell of several values."""
        if isinstance(value, datetime):
            return value.strftime("%-d.%-m.%Y %H:%M")
        if isinstance(value, date):
            return value.strftime("%-d.%-m.%Y")
        if isinstance(value, float) and value.is_integer():
            return str(int(value))
        return str(value)

    # Writing

    def _get_formats(self, workbook):
        return {
            "group": workbook.add_format(
                {"bold": True, "bg_color": "#D9E1F2", "border": 1, "valign": "top"}
            ),
            "header": workbook.add_format(
                {
                    "bold": True,
                    "text_wrap": True,
                    "valign": "top",
                    "bg_color": "#F2F2F2",
                    "bottom": 1,
                }
            ),
            "text": workbook.add_format({"text_wrap": True, "valign": "top"}),
            "number": workbook.add_format({"valign": "top", "align": "left"}),
            "date": workbook.add_format(
                {"num_format": "d.m.yyyy", "valign": "top", "align": "left"}
            ),
            "datetime": workbook.add_format(
                {"num_format": "d.m.yyyy hh:mm", "valign": "top", "align": "left"}
            ),
        }

    def _write_value(self, sheet, row, col, value, formats):
        if isinstance(value, datetime):
            sheet.write_datetime(row, col, value, formats["datetime"])
        elif isinstance(value, date):
            sheet.write_datetime(row, col, value, formats["date"])
        elif isinstance(value, int | float) and not isinstance(value, bool):
            sheet.write_number(row, col, value, formats["number"])
        else:
            sheet.write_string(row, col, value or "", formats["text"])

    def _write_headers(self, sheet, record_columns, answer_columns, formats):
        """A row of survey titles over their answer columns, then the titles."""
        col = 0
        for title, width, _getter in record_columns:
            sheet.write_blank(0, col, None, formats["group"])
            sheet.write_string(1, col, title, formats["header"])
            sheet.set_column(col, col, width)
            col += 1
        first_col = col
        for index, (survey, title, width, _key) in enumerate(answer_columns):
            sheet.write_string(1, col, title, formats["header"])
            sheet.set_column(col, col, width)
            last_of_survey = (
                index + 1 == len(answer_columns)
                or answer_columns[index + 1][0] != survey
            )
            if last_of_survey:
                if first_col == col:
                    sheet.write_string(0, col, survey.title, formats["group"])
                else:
                    sheet.merge_range(
                        0, first_col, 0, col, survey.title, formats["group"]
                    )
                first_col = col + 1
            col += 1
        sheet.set_row(1, 45)

    def generate_xlsx_report(self, workbook, data, records):
        formats = self._get_formats(workbook)
        sheet = workbook.add_worksheet(self._get_sheet_name())
        rows = self._get_report_rows(records)
        user_inputs = self.env["survey.user_input"].union(
            *(answers for _record, answers in rows)
        )
        record_columns = self._get_record_columns()
        answer_columns = self._get_answer_columns(user_inputs.survey_id.sorted("id"))
        self._write_headers(sheet, record_columns, answer_columns, formats)
        lines_by_answer = self._get_answer_lines(user_inputs)

        for row, (record, answers) in enumerate(rows, start=HEADER_ROWS):
            for col, (_title, _width, getter) in enumerate(record_columns):
                self._write_value(sheet, row, col, getter(record), formats)
            for col, (_survey, _title, _width, key) in enumerate(
                answer_columns, start=len(record_columns)
            ):
                lines = [
                    line
                    for answer in answers
                    for line in lines_by_answer[answer.id].get(key, [])
                ]
                if lines:
                    self._write_value(
                        sheet, row, col, self._get_cell_value(lines), formats
                    )

        last_col = len(record_columns) + len(answer_columns) - 1
        sheet.freeze_panes(HEADER_ROWS, self._get_frozen_column_count())
        sheet.autofilter(1, 0, len(rows) + 1, last_col)
        # A wide report prints on several pages: each tells whose answers it has
        sheet.set_landscape()
        sheet.repeat_rows(0, HEADER_ROWS - 1)
        sheet.repeat_columns(0, self._get_frozen_column_count() - 1)
