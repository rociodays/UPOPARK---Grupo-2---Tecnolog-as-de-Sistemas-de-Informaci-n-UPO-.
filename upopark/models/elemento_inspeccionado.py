from odoo import api, fields, models
from odoo.exceptions import ValidationError


class ElementoInspeccionado(models.Model):
    _name = 'upopark.elemento_inspeccionado'
    _description = 'Elemento inspeccionado'
    _rec_name = 'strNombre'
    _order = 'iSecuencia, id'
    _sql_constraints = [
        ('secuencia_no_negativa', 'CHECK("iSecuencia" >= 0)',
         'La secuencia del elemento no puede ser negativa.'),
    ]

    inspeccion_id = fields.Many2one(
        'upopark.inspeccion', string='Inspección',
        required=True, ondelete='cascade', index=True,
    )
    strNombre = fields.Char(string='Punto de comprobación', required=True)
    iSecuencia = fields.Integer(string='Secuencia', required=True, default=10)
    selResultado = fields.Selection(
        [('pending', 'Pendiente'), ('passed', 'Conforme'), ('failed', 'No conforme')],
        string='Resultado', default='pending', required=True,
    )

    bConforme = fields.Boolean(string='Conforme', compute='_compute_conforme', store=True)

    @api.depends('selResultado')
    def _compute_conforme(self):
        for record in self:
            record.bConforme = record.selResultado == 'passed'

    def action_marcar_conforme(self):
        self.write({'selResultado': 'passed'})

    def action_marcar_no_conforme(self):
        self.write({'selResultado': 'failed'})

    def action_marcar_pendiente(self):
        self.write({'selResultado': 'pending'})

    @api.constrains('strNombre')
    def _check_strNombre_vacio(self):
        for record in self:
            if not (record.strNombre or "").strip():
                raise ValidationError('Nombre: introduce un valor no vacío.')

    @api.constrains('strNombre')
    def _check_strNombre_longitud(self):
        for record in self:
            if len(record.strNombre or "") > 200:
                raise ValidationError('Nombre: no puede superar 200 caracteres.')

    @api.constrains('inspeccion_id')
    def _check_inspeccion_id_existente(self):
        for record in self:
            if not record.inspeccion_id or not record.inspeccion_id.exists():
                raise ValidationError('Registro padre: selecciona un registro existente.')

    @api.constrains('iSecuencia')
    def _check_secuencia(self):
        for record in self:
            if record.iSecuencia < 0:
                raise ValidationError('La secuencia no puede ser negativa.')

    @api.constrains('strNombre', 'inspeccion_id')
    def _check_nombre_repetido(self):
        for record in self:
            if record.inspeccion_id and record.strNombre and self.search_count([('id', '!=', record.id), ('inspeccion_id', '=', record.inspeccion_id.id), ('strNombre', '=', record.strNombre)]):
                raise ValidationError('Ya hay un punto o tarea con ese nombre en este registro.')

    @api.onchange('strNombre')
    def _onchange_normalizar_strNombre(self):
        for record in self:
            if record.strNombre:
                record.strNombre = record.strNombre.strip()

    @api.onchange('inspeccion_id')
    def _onchange_secuencia(self):
        for record in self:
            if record.inspeccion_id and not record._origin.id and record.iSecuencia == 10:
                hermanos = record.inspeccion_id.elemento_inspeccionado_ids.filtered(lambda item: item != record)
                if hermanos:
                    record.iSecuencia = max(hermanos.mapped('iSecuencia')) + 10

    def action_ver_padre(self):
        self.ensure_one()
        return {'type': 'ir.actions.act_window', 'res_model': 'upopark.inspeccion', 'res_id': self.inspeccion_id.id, 'view_mode': 'form', 'views': [(False, 'form')], 'target': 'current'}
