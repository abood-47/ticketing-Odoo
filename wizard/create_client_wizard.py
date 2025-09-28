from email.policy import default
from re import search
from tokenize import String
from datetime import date
from odoo import api, fields, models,_
from odoo.fields import One2many
from odoo.tests import users

class CreateClientWizard(models.TransientModel):
    _name = "create.client.wizard"
    _description = "Create Client Wizard"

    name = fields.Char(String="Name")
    email = fields.Char(String="Email")
    password = fields.Char(String="Password")

    def create_client(self):
        client_id = self.env['res.users'].sudo().create({
            'name': self.name,
            'login': self.email,
            'password': self.password,
            'email' : self.email
        })
        self.env.ref("ticketing_support.group_ticket_client").sudo().users = [(4, client_id.id)]

        mail_values = {
            'subject': 'Account Created',
            'body_html': f"""
    
                <p>Dear {self.name},</p>

                <p>Your account has been successfully created. Below are your login details:</p>

                <ul>
                    <li><strong>Email:</strong> {self.email}</li>
                    <li><strong>Password:</strong> {self.password}</li>
                </ul>
            
                <p>You can now log in and start using the system. Please make sure to change your password after your first login for security reasons.</p>
            
                <p>Best regards,<br/>
                The Support Team</p>
            """,
            'email_to': client_id.partner_id.email,
            'author_id': self.env.user.id,
        }
        self.env['mail.mail'].create(mail_values).send()


