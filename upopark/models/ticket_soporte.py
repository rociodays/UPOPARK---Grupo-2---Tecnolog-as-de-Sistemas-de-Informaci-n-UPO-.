from odoo import models, fields, api
from odoo.exceptions import ValidationError

class TicketSoporte(models.Model):
    _name = 'upopark.ticket_soporte'
    _description = 'Tickets de Soporte'
    _rec_name = 'referencia'

    referencia = fields.Char(string='Referencia', required=True)
    asunto = fields.Char(string='Asunto', required=True)
    descripcion = fields.Text(string='Descripción')
    fecha_creacion = fields.Datetime(string='Fecha de Creación', default=fields.Datetime.now)
    
    prioridad_id = fields.Many2one('upopark.prioridad', string='Prioridad', ondelete='restrict')
    contacto_id = fields.Many2one('upopark.contacto', string='Contacto', ondelete='restrict')
    mensaje_ids = fields.One2many('upopark.mensaje_ticket', 'ticket_id', string='Mensajes')

    num_mensajes = fields.Integer(string='Nº de Mensajes', compute='_compute_num_mensajes', store=True)

    _sql_constraints = [
        ('referencia_uniq', 'UNIQUE(referencia)', 'La referencia del ticket ya está registrada.'),
    ]

    @api.depends('mensaje_ids')
    def _compute_num_mensajes(self):
        for record in self:
            record.num_mensajes = len(record.mensaje_ids)

    @api.onchange('fecha_creacion')
    def _onchange_fecha_creacion(self):
        if self.fecha_creacion and self.fecha_creacion > fields.Datetime.now():
            self.fecha_creacion = fields.Datetime.now()
            raise ValidationError('La fecha de creación no puede ser futura.')

    @api.constrains('referencia')
    def _check_referencia(self):
        for record in self:
            if record.referencia and len(record.referencia) < 3:
                raise ValidationError('La referencia debe tener al menos 3 caracteres.')
