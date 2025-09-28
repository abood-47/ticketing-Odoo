from email.policy import default
from re import search
from tokenize import String
from datetime import date
from odoo import api, fields, models,_
from odoo.fields import One2many
from odoo.tests import users
from datetime import timedelta

class ProductInherit(models.Model):
    _inherit = "product.template"

    manager_id = fields.Many2one('hr.employee',string='Manager')
    related_count = fields.Integer(string="Related Tickets", compute="_compute_related_count")

    def _compute_related_count(self):
        for rec in self:
            rec.related_count = self.env["register.ticket"].search_count([('product_id', '=', rec.id)])

    def action_open_related_tickets(self):
        return {
            'name': "Related tickets",
            'type': 'ir.actions.act_window',
            'res_model': 'register.ticket',
            'view_mode': 'tree,form',
            'domain': [('product_id', '=', self.id)],
            'context': dict(self.env.context, default_existing_id=self.id)
        }
    @api.onchange('manager_id')
    def _onchange_manager_add_to_manager_group(self):
        if self.manager_id and self.manager_id.user_id:
            manager_group = self.env.ref('ticketing_support.group_ticket_manager')
            if manager_group not in self.manager_id.user_id.groups_id:
                self.manager_id.user_id.write({
                    'groups_id': [(4, manager_group.id)]
                })