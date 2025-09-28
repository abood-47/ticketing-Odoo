from email.policy import default
from re import search
from tokenize import String
from datetime import date
from odoo import api, fields, models,_
from odoo.fields import One2many
from odoo.tests import users
from datetime import timedelta

class Tickets(models.Model):
    _name = "register.ticket"
    _description = "Ticket"
    _inherit = ['mail.thread','mail.activity.mixin']
    _rec_name = 'reference'

    reference = fields.Char( required=True, default=lambda self: _('New'))
    client_id = fields.Many2one('res.users',strnig='Client ID' ,default=lambda self: self.env.user.id)
    state = fields.Selection([('draft', 'Draft'), ('submit', 'Submitted'), ('review', 'Reviewing'), ('done','Done'),('cancel', 'Cancelled')],default='draft')
    active = fields.Boolean("Active", default=True)
    register_date = fields.Date(string="Register Date", default=fields.Date.today)
    report = fields.Html(string='Report',tracking=True)
    product_id = fields.Many2one('product.template',string='Product')
    manager_id = fields.Many2one(related='product_id.manager_id')
    support_employee_id = fields.Many2one('hr.employee',string='Support team member')
    incomplete = fields.Boolean(default='False')
    is_action_client_edit_done = fields.Boolean(string="Action Done", default=False)
    amount = fields.Float(String='Amount')

    def action_open_edit_wizard(self):
        return {
            'name': 'Edit Report',
            'type': 'ir.actions.act_window',
            'res_model': 'client.edit.wizard',
            'view_mode': 'form',
            'target': 'new',
        }
    def action_complete(self):
        self.state = "done"
        self.incomplete = False
        activity_type = 'mail.mail_activity_data_todo'
        model = self._name
        note = _("Ticket #%s has been marked as DONE on %s.\n\nCompleted by: %s \nBest regards") % (
            self.reference,
            self.write_date.strftime("%Y-%m-%d"),
            self.support_employee_id.name
        )
        date = fields.Date.today()
        self.activity_ids.action_feedback(feedback='So much feedback')
        notification = {
            'activity_type_id': self.env.ref(activity_type).id,
            'res_id': self.id,
            'res_model_id': self.env['ir.model']._get(model).id,
            'icon': 'fa-pencil-square-o',
            'date_deadline': date,
            'user_id': self.client_id.id,
            'note': note
        }
        self.env['mail.activity'].create(notification)
    def action_open_incomplete_wizard(self):
        return {
            'name': 'Incomplete Ticket',
            'type': 'ir.actions.act_window',
            'res_model': 'employee.reject.wizard',
            'view_mode': 'form',
            'target': 'new',
        }

    @api.model
    def create(self, vals):
        vals['reference'] = self.env['ir.sequence'].next_by_code('register.ticket')
        return super(Tickets, self).create(vals)

    def action_open_assign_wizard(self):
        return {
            'name': 'Assign Support Employee',
            'type': 'ir.actions.act_window',
            'res_model': 'assign.employee.wizard',
            'view_mode': 'form',
            'target': 'new',
        }

    def action_submit(self):
        self.state = "submit"
        activity_type = 'mail.mail_activity_data_todo'
        model = self._name
        self.state = "submit"
        note = _(
            "Hello %s,\n\nYou are now responsible for assigning a support team member to ticket %s."
        ) % (self.manager_id.name, self.reference)
        date = fields.Date.today()
        notification = {
            'activity_type_id': self.env.ref(activity_type).id,
            'res_id': self.id,
            'res_model_id': self.env['ir.model']._get(model).id,
            'icon': 'fa-pencil-square-o',
            'date_deadline': date,
            'user_id': self.manager_id.user_id.id,
            'note': note
        }
        self.env['mail.activity'].create(notification)


    def action_support_employee(self):
        self.state = "review"

    @api.onchange('support_employee_id')
    def _onchange_team_add_to_team_group(self):
        if self.support_employee_id and self.support_employee_id.user_id:
            team_support_group = self.env.ref('ticketing_support.group_ticket_team')
            if team_support_group not in self.support_employee_id.user_id.groups_id:
                self.support_employee_id.user_id.write({
                    'groups_id': [(4, team_support_group.id)]
                })

    def action_done_registration(self):
        self.state = "done"

    def action_cancel(self):
        self.state = "cancelled"
    def confirm_button(self):
        activity_type = 'mail.mail_activity_data_todo'
        model = self._name
        note = _(
            "Hello %s,\n\nclient %s has modified ticket %s."
        ) % (self.support_employee_id.name,self.client_id, self.reference)
        date = fields.Date.today()
        notification = {
            'activity_type_id': self.env.ref(activity_type).id,
            'res_id': self.id,
            'res_model_id': self.env['ir.model']._get(model).id,
            'icon': 'fa-pencil-square-o',
            'date_deadline': date,
            'user_id': self.support_employee_id.user_id.id,
            'note': note
        }
        self.env['mail.activity'].create(notification)
    @api.onchange('state')
    def _onchange_state_done(self):
        if self.state == 'done':
            activity_type = 'mail.mail_activity_data_todo'
            model = self._name
            note = _(
                "Hello %s,\n\nticket %s state is done check the final result!."
            ) % (self.client_id.name, self.reference)
            date = fields.Date.today()
            notification = {
                'activity_type_id': self.env.ref(activity_type).id,
                'res_id': self.id,
                'res_model_id': self.env['ir.model']._get(model).id,
                'icon': 'fa-pencil-square-o',
                'date_deadline': date,
                'user_id': self.client_id.user_id.id,
                'note': note
            }
            self.env['mail.activity'].create(notification)

    def action_confirm(self):
        activity_type = 'mail.mail_activity_data_todo'
        model = self._name
        note = _(
            "Hello %s,\n\nclient %s has confirmed ticket %s ,check the final result!."
        ) % (self.manager_id.name,self.client_id, self.reference)
        date = fields.Date.today()
        notification = {
            'activity_type_id': self.env.ref(activity_type).id,
            'res_id': self.id,
            'res_model_id': self.env['ir.model']._get(model).id,
            'icon': 'fa-pencil-square-o',
            'date_deadline': date,
            'user_id': self.manager_id.user_id.id,
            'note': note
        }
        self.env['mail.activity'].create(notification)