from odoo import models, fields, api
from odoo.exceptions import ValidationError

class NivelAcceso(models.Model):
    _name = 'upopark.nivel_acceso'
    _description = 'Grado de acceso requerido para entrar en una zona'

    nivel = fields.Integer(string='Nivel', required=True)
    descripcion = fields.Char(string='Descripción', size=60, required=True)

    nivel_acceso_zona = fields.One2many('upopark.zona', 'zona_nivel_acceso', string='Zonas')

    _sql_constraints = [
        ('nivel_unique', 'UNIQUE(nivel)', 'Ya existe ese Nivel de Acceso.'),
    ]

    @api.constrains('nivel')
    def _check_nivel(self):
        for record in self:
            if record.nivel < 0:
                raise ValidationError('El nivel no puede ser inferior a 0')
