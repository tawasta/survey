.. image:: https://img.shields.io/badge/licence-AGPL--3-blue.svg
        :target: http://www.gnu.org/licenses/agpl-3.0-standalone.html
        :alt: License: AGPL-3

=============================
Survey User Input Report XLSX
=============================
* Print an xlsx report from survey user inputs, one row per participation.
* The first columns tell the survey, the respondent (contact or nickname),
  the email, the creation time, the status and whether the participation is
  a test entry.
* Then each survey of the report has its questions as columns, under a row
  with the survey title. Sections are not columns. A matrix has a column per
  row ("Question: row") and a choice or matrix question that allows comments
  has its own comment column.
* Answers are written from their own values: numbers and scales as numbers,
  dates and times as Excel dates in the user's timezone, several choices
  separated by commas. Skipped questions are left empty.
* The header rows and the first two columns stay visible when scrolling, the
  columns can be filtered and long texts wrap.
* Other reports can use the same layout with other rows, for example one row
  per event registration with the answers of several surveys: they extend
  ``_get_report_rows`` and ``_get_record_columns``.

Configuration
=============
\-

Usage
=====
* Select participations in Surveys > Participations and click Print >
  Survey Participations (Excel), or print one participation from its form.

Known issues / Roadmap
======================
* The report has one row per participation: an event attendee who answered
  several surveys has several rows. A report with one row per registration
  extends this report with its own rows.

Credits
=======

Contributors
------------

* Miika Nissi <miika.nissi@futural.fi>
* Timo Talvitie <timo.talvitie@futural.fi>
* Joona Isoaho <joona.isoaho@futural.fi>
* Valtteri Lattu <valtteri.lattu@futural.fi>

Maintainer
----------

.. image:: http://futural.fi/templates/tawastrap/images/logo.png
        :alt: Futural Oy
        :target: http://futural.fi/

This module is maintained by Futural Oy
