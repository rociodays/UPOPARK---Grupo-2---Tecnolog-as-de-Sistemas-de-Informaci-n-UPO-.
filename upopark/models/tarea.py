from odoo import api, fields, models
from odoo.exceptions import ValidationError


class TareaMantenimiento(models.Model):
    _name = 'upopark.tarea'
    _description = 'Tarea de mantenimiento'
    _rec_name = 'strNombre'
    _order = 'iSecuencia, id'
    _sql_constraints = [
        ('secuencia_no_negativa', 'CHECK("iSecuencia" >= 0)',
         'La secuencia de la tarea no puede ser negativa.'),
    ]

    orden_trabajo_id = fields.Many2one(
        'upopark.orden_trabajo', string='Orden de trabajo', required=True,
        ondelete='cascade', index=True,
    )
    strNombre = fields.Char(string='Tarea', required=True)
    iSecuencia = fields.Integer(string='Secuencia', required=True, default=10)

    bCompletada = fields.Boolean(string='Completada', default=False)

    def action_completar(self):
        self.write({'bCompletada': True})

    def action_reabrir(self):
        self.write({'bCompletada': False})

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

    @api.constrains('orden_trabajo_id')
    def _check_orden_trabajo_id_existente(self):
        for record in self:
            if not record.orden_trabajo_id or not record.orden_trabajo_id.exists():
                raise ValidationError('Registro padre: selecciona un registro existente.')

    @api.constrains('iSecuencia')
    def _check_secuencia(self):
        for record in self:
            if record.iSecuencia < 0:
                raise ValidationError('La secuencia no puede ser negativa.')

    @api.constrains('strNombre', 'orden_trabajo_id')
    def _check_nombre_repetido(self):
        for record in self:
            if record.orden_trabajo_id and record.strNombre and self.search_count([('id', '!=', record.id), ('orden_trabajo_id', '=', record.orden_trabajo_id.id), ('strNombre', '=', record.strNombre)]):
                raise ValidationError('Ya hay un punto o tarea con ese nombre en este registro.')

    @api.onchange('strNombre')
    def _onchange_normalizar_strNombre(self):
        for record in self:
            if record.strNombre:
                record.strNombre = record.strNombre.strip()

    @api.onchange('orden_trabajo_id')
    def _onchange_secuencia(self):
        for record in self:
            if record.orden_trabajo_id and not record._origin.id and record.iSecuencia == 10:
                hermanos = record.orden_trabajo_id.tarea_ids.filtered(lambda item: item != record)
                if hermanos:
                    record.iSecuencia = max(hermanos.mapped('iSecuencia')) + 10

    def action_ver_padre(self):
        self.ensure_one()
        return {'type': 'ir.actions.act_window', 'res_model': 'upopark.orden_trabajo', 'res_id': self.orden_trabajo_id.id, 'view_mode': 'form', 'views': [(False, 'form')], 'target': 'current'}
