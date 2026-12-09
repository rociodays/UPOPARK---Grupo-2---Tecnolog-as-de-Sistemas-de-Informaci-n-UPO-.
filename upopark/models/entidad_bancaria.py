from odoo import api, fields, models
from odoo.exceptions import ValidationError


class EntidadBancaria(models.Model):
    _name = 'upopark.entidad_bancaria'
    _description = 'Entidad Bancaria'
    _rec_name = 'nombre'

    _sql_constraints = [
        ('entidad_bancaria_codigo_uniq', 'UNIQUE(codigo)',
         'Ya existe una entidad bancaria con ese código.'),
    ]

    codigo = fields.Char(string='Código', required=True)
    nombre = fields.Char(string='Nombre', required=True)
    bic = fields.Char(string='BIC')
    metodo_pago_ids = fields.Many2many(
        'upopark.metodo_pago', 'upopark_entidad_metodo_rel',
        'entidad_id', 'metodo_id', string='Métodos de Pago',
    )

    @api.onchange('bic')
    def _onchange_bic(self):
        for record in self:
            if record.bic:
                record.bic = record.bic.strip().replace(' ', '').upper()

    @api.constrains('bic')
    def _check_bic(self):
        for record in self:
            if record.bic:
                bic = record.bic.strip().replace(' ', '').upper()
                if len(bic) not in (8, 11) or not bic.isascii() or not bic.isalnum():
                    raise ValidationError('El BIC debe contener 8 u 11 caracteres alfanuméricos.')
