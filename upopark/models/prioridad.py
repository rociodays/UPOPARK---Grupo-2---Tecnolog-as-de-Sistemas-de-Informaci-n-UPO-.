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

    @api.constrains('nombre')
    def _check_nombre_longitud(self):
        for record in self:
            if record.nombre and len(record.nombre) < 3:
                raise ValidationError('El nombre debe tener al menos 3 caracteres.')

    @api.constrains('nombre')
    def _check_nombre_numeros(self):
        for record in self:
            if record.nombre and any(char.isdigit() for char in record.nombre):
                raise ValidationError('El nombre no debe contener números.')

    @api.constrains('nombre', 'descripcion')
    def _check_descripcion_igual_nombre(self):
        for record in self:
            if record.descripcion and record.nombre and record.descripcion.lower() == record.nombre.lower():
                raise ValidationError('La descripción no puede ser idéntica al nombre.')

    @api.constrains('nombre')
    def _check_nombre_caracter_unico(self):
        for record in self:
            if record.nombre and len(record.nombre.strip()) == 1:
                raise ValidationError('El nombre es demasiado corto.')

    @api.model
    def cambiar_descripcion(self, prioridad_id, nueva_descripcion):
        prioridad = self.browse(prioridad_id)
        if prioridad.exists():
            prioridad.write({'descripcion': nueva_descripcion})

    @api.model
    def eliminar_prioridad_seguro(self, prioridad_id):
        prioridad = self.browse(prioridad_id)
        if not prioridad.exists():
            raise ValidationError('La prioridad no existe.')
        if prioridad.ticket_ids:
            raise ValidationError('No puedes eliminar una prioridad con tickets asociados.')
        prioridad.unlink()

    @api.model
    def asignar_prioridad_masiva(self, ticket_ids, prioridad_id):
        tickets = self.env['upopark.ticket_soporte'].browse(ticket_ids)
        tickets.write({'prioridad_id': prioridad_id})

    @api.model
    def obtener_ticket_mas_antiguo(self, prioridad_id):
        prioridad = self.browse(prioridad_id)
        if prioridad.ticket_ids:
            return prioridad.ticket_ids.sorted('fecha_creacion')[0]
        return False
