def migrate(cr, version):
    """Drop the translations of the renamed report, so that the update loads
    them again from the module's translation files: an update keeps existing
    translations, and they would keep the old name."""
    cr.execute(
        """
        UPDATE ir_act_report_xml report
           SET name = jsonb_build_object('en_US', report.name->>'en_US')
          FROM ir_model_data data
         WHERE data.model = 'ir.actions.report'
           AND data.module = 'survey_user_input_report_xlsx'
           AND data.name = 'survey_user_input_xlsx'
           AND report.id = data.res_id
        """
    )
