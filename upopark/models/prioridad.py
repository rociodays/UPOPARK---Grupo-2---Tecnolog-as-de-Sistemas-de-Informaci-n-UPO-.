from odoo import models, fields, api
from odoo.exceptions import ValidationError

class Prioridad(models.Model):
    _name = 'upopark.prioridad'
    _description = 'Prioridad de Tickets'
    _rec_name = 'nombre'

    nombre = fields.Char(string='Prioridad', required=True)
    descripcion = fields.Char(string='Descripción')
    
    ticket_ids = fields.One2many('upopark.ticket_soporte', 'prioridad_id', string='Tickets')

    num_tickets = fields.Integer(string='Nº de Tickets', compute='_compute_num_tickets', store=True)

    _sql_constraints = [
        ('nombre_uniq', 'UNIQUE(nombre)', 'La prioridad ya está registrada.'),
    ]

    @api.depends('ticket_ids')
    def _compute_num_tickets(self):
        for record in self:
            record.num_tickets = len(record.ticket_ids)

    @api.onchange('nombre')
    def _onchange_nombre(self):
        if self.nombre:
            self.nombre = self.nombre.strip().capitalize()

    @api.constrains('descripcion')
    def _check_descripcion(self):
        for record in self:
            if record.descripcion and len(record.descripcion) > 250:
                raise ValidationError('La descripción no puede superar los 250 caracteres.')
