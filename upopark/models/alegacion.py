from odoo import models, fields, api
from odoo.exceptions import ValidationError


class Alegacion(models.Model):
    _name = 'upopark.alegacion'
    _description = 'Alegación Administrativa'

    name = fields.Char(string='Nº Registro Alegación', required=True)
    argumento = fields.Text(string='Cuerpo de la Alegación', required=True)
    estado = fields.Selection(
        [('pendiente', 'Pendiente'), ('resuelta', 'Resuelta')],
        string='Estado',
        default='pendiente',
        required=True
    )
    usuario_id = fields.Many2one('upopark.usuario', string='Usuario que alega', required=True)

    longitud_argumento = fields.Integer(string='Longitud del Texto', compute='_compute_longitud_argumento', store=True)
    pendiente_resolucion = fields.Boolean(string='Pendiente de Resolución', compute='_compute_pendiente_resolucion', store=True)

    _sql_constraints = [
        ('name_uniq', 'UNIQUE(name)', 'El número de registro de la alegación ya existe.'),
    ]

    @api.depends('argumento')
    def _compute_longitud_argumento(self):
        for record in self:
            record.longitud_argumento = len(record.argumento.strip()) if record.argumento else 0

    @api.depends('estado')
    def _compute_pendiente_resolucion(self):
        for record in self:
            record.pendiente_resolucion = (record.estado == 'pendiente')

    @api.onchange('name')
    def _onchange_name(self):
        if self.name:
            self.name = self.name.strip().upper()

    @api.onchange('usuario_id')
    def _onchange_usuario_id(self):
        if self.usuario_id and not self.name:
            self.name = f"ALG-{self.usuario_id.dni}-"

    @api.constrains('argumento')
    def _check_argumento_minimo(self):
        for record in self:
            if not record.argumento or len(record.argumento.strip()) < 15:
                raise ValidationError('El cuerpo de la alegación debe contener al menos 15 caracteres.')

    @api.constrains('name')
    def _check_formato_registro(self):
        for record in self:
            if record.name and len(record.name.strip()) < 4:
                raise ValidationError('El número de registro de la alegación debe tener al menos 4 caracteres.')
