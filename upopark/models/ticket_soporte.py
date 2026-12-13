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

    @api.constrains('asunto')
    def _check_asunto_longitud(self):
        for record in self:
            if record.asunto and len(record.asunto) < 5:
                raise ValidationError('El asunto debe tener al menos 5 caracteres.')

    @api.constrains('descripcion')
    def _check_descripcion_longitud(self):
        for record in self:
            if record.descripcion and len(record.descripcion) < 10:
                raise ValidationError('La descripción debe tener al menos 10 caracteres.')

    @api.constrains('fecha_creacion')
    def _check_fecha_no_futura(self):
        for record in self:
            if record.fecha_creacion and record.fecha_creacion > fields.Datetime.now():
                raise ValidationError('La fecha no puede ser futura.')

    @api.constrains('contacto_id', 'mensaje_ids')
    def _check_contacto_con_mensajes(self):
        for record in self:
            if record.mensaje_ids and not record.contacto_id:
                raise ValidationError('Debes asignar un contacto si hay mensajes.')

    @api.model
    def cambiar_prioridad_ticket(self, ticket_id, prioridad_id):
        ticket = self.browse(ticket_id)
        if ticket.exists():
            ticket.write({'prioridad_id': prioridad_id})

    @api.model
    def eliminar_ticket_seguro(self, ticket_id):
        ticket = self.browse(ticket_id)
        if not ticket.exists():
            raise ValidationError('El ticket no existe.')
        if ticket.mensaje_ids:
            raise ValidationError('No puedes eliminar un ticket con mensajes.')
        ticket.unlink()

    @api.model
    def obtener_ultimo_mensaje(self, ticket_id):
        ticket = self.browse(ticket_id)
        if ticket.mensaje_ids:
            return ticket.mensaje_ids.sorted('fecha_hora', reverse=True)[0].texto
        return "Sin mensajes"

    @api.model
    def cambiar_asunto_ticket(self, ticket_id, nuevo_asunto):
        ticket = self.browse(ticket_id)
        if ticket.exists():
            ticket.write({'asunto': nuevo_asunto})
