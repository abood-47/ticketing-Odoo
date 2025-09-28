from odoo import api, fields, models,_
from datetime import timedelta
from odoo.exceptions import UserError

class ClientEditWizard(models.TransientModel):
    _name = "client.edit.wizard"
    _description = "Client Edit Wizard"

    report = fields.Html(string='Edited Report')
    def action_client_edit(self):
        ticket_id = self._context.get('active_id')
        if ticket_id:
            ticket = self.env['register.ticket'].browse(ticket_id)
            ticket.write({
                'report': self.report,
                'incomplete': False
            })
            ticket.activity_ids.action_feedback(feedback='So much feedback')
            activity_type = 'mail.mail_activity_data_todo'
            note = _("client %s has successfully edited ticket %s") % (
                ticket.client_id.name,ticket.id
            )
            date = fields.Date.today()

            notification = {
                'activity_type_id': self.env.ref(activity_type).id,
                'res_id': ticket.id,
                'res_model_id': self.env['ir.model']._get(ticket._name).id,
                'icon': 'fa-pencil-square-o',
                'date_deadline': date,
                'user_id': ticket.support_employee_id.user_id.id,
                'note': note,
            }
            self.env['mail.activity'].create(notification)
            ticket.is_action_client_edit_done = True