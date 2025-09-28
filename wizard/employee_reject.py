from email.policy import default
from re import search
from tokenize import String
from datetime import date
from odoo import api, fields, models,_
from odoo.fields import One2many
from odoo.tests import users

class IncompleteInformationWizard(models.TransientModel):
    _name = "employee.reject.wizard"
    _description = "Incomplete Information wizard"

    report = fields.Html(string='Report')

    def action_incomplete_wizard(self):
        ticket_id = self._context.get('active_ids') or self._context.get('active_id')
        if ticket_id:
            ticket = self.env['register.ticket'].browse(ticket_id)

            ticket.write({
                'state': 'review',
                'incomplete' : True,
            })
            ticket.activity_ids.action_feedback(feedback='So much feedback')
            activity_type = 'mail.mail_activity_data_todo'
            note = self.report
            date = fields.Date.today()
            notification = {
                'activity_type_id': self.env.ref(activity_type).id,
                'res_id': ticket.id,
                'res_model_id': self.env['ir.model']._get(ticket._name).id,
                'icon': 'fa-pencil-square-o',
                'date_deadline': date,
                'user_id': ticket.client_id.id,
                'note': note,
            }
            self.env['mail.activity'].create(notification)
            
