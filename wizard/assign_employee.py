from odoo import api, fields, models,_
from datetime import timedelta
from odoo.exceptions import UserError

class AssignEmployeeWizard(models.TransientModel):
    _name = "assign.employee.wizard"
    _description = "Assign support employee"

    def _default_employee(self):
        return self.env.context.get('default_employee_id') or self.env['hr.employee'].search(
            [('user_id', '=', self.env.uid)], limit=1)
    manager_id = fields.Many2one('hr.employee', string="Manager", required=True, track_visibility='always',
                                 default=_default_employee, readonly=True)
    employee_id = fields.Many2one('hr.employee', string="Employee", required=True,
                                  domain="[('parent_id', '=', manager_id)]")

    def action_support_employee(self):
        ticket_id = self._context.get('active_ids') or self._context.get('active_id')
        if ticket_id:
            ticket = self.env['register.ticket'].browse(ticket_id)

            ticket.write({
                'support_employee_id': self.employee_id.id,
                'state': 'review',
                'incomplete': False
            })
            if self.employee_id and self.employee_id.user_id:
                team_group = self.env.ref('ticketing_support.group_ticket_team')
                if team_group not in self.employee_id.user_id.groups_id:
                    self.employee_id.user_id.sudo().write({
                        'groups_id': [(4, team_group.id)]
                    })
            print(ticket.reference)
            ticket.activity_ids.action_feedback(feedback='So much feedback')
            activity_type = 'mail.mail_activity_data_todo'
            note = _("%s , Kindly review the details of this ticket %s at your earliest convenience.") % (
                self.employee_id.name,ticket.reference
            )
            date = fields.Date.today()

            notification = {
                'activity_type_id': self.env.ref(activity_type).id,
                'res_id': ticket.id,
                'res_model_id': self.env['ir.model']._get(ticket._name).id,
                'icon': 'fa-pencil-square-o',
                'date_deadline': date,
                'user_id': self.employee_id.user_id.id,
                'note': note,
            }
            self.env['mail.activity'].create(notification)
