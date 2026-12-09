from odoo import models, fields, api
from odoo.exceptions import ValidationError
import re


class Organizacion(models.Model):
    _name = 'upopark.organizacion'
    _description = 'Organización / Empresa'

    name = fields.Char(string='Nombre de Organización', required=True)
    cif = fields.Char(string='CIF', required=True)

    usuario_ids = fields.One2many('upopark.usuario', 'organizacion_id', string='Usuarios Asociados')

    num_usuarios = fields.Integer(string='Número de Usuarios', compute='_compute_num_usuarios', store=True)

    _sql_constraints = [
        ('cif_uniq', 'UNIQUE(cif)', 'El CIF de la organización ya está registrado.'),
        ('name_uniq', 'UNIQUE(name)', 'Ya existe una organización con ese nombre.'),
    ]

    @api.depends('usuario_ids')
    def _compute_num_usuarios(self):
        for record in self:
            record.num_usuarios = len(record.usuario_ids)

    @api.onchange('cif')
    def _onchange_cif(self):
        if self.cif:
            self.cif = self.cif.strip().upper()

    @api.constrains('cif')
    def _check_formato_cif(self):
        for record in self:
            if record.cif and not re.match(r'^[ABCDEFGHJKLMNPQRSUVW]\d{7}[0-9A-J]$', record.cif.strip().upper()):
                raise ValidationError('El formato del CIF es incorrecto (ej. A12345678).')