from odoo import api, fields, models
from odoo.exceptions import ValidationError


class PlanPreventivo(models.Model):
    _name = 'upopark.plan_preventivo'
    _description = 'Plan preventivo de un recurso'
    _rec_name = 'strCodigo'
    _rec_names_search = ['strCodigo', 'strDescripcion']
    _order = 'strCodigo'
    _sql_constraints = [
        ('codigo_unique', 'UNIQUE("strCodigo")', 'El código del plan preventivo ya existe.'),
    ]

    strCodigo = fields.Char(string='Código', required=True, copy=False)
    strDescripcion = fields.Text(string='Descripción', required=True)
    recurso_id = fields.Many2one(
        'upopark.recurso', string='Recurso', required=True,
        ondelete='restrict', index=True,
    )

    @api.depends('strCodigo')
    def _compute_display_name(self):
        for rsPlan in self:
            rsPlan.display_name = rsPlan.strCodigo or 'Nuevo plan preventivo'

    active = fields.Boolean(string='Activo', default=True)
    iNumeroIndisponibilidades = fields.Integer(string='Indisponibilidades del recurso', compute='_compute_numero_indisponibilidades')

    @api.depends('recurso_id')
    def _compute_numero_indisponibilidades(self):
        for record in self:
            record.iNumeroIndisponibilidades = self.env['upopark.indisponibilidad'].search_count([('recurso_id', '=', record.recurso_id.id)]) if record.recurso_id else 0

    def action_archivar_plan(self):
        self.write({'active': False})

    def action_reactivar_plan(self):
        self.write({'active': True})

    @api.constrains('strCodigo')
    def _check_strCodigo_vacio(self):
        for record in self:
            if not (record.strCodigo or "").strip():
                raise ValidationError('Código: introduce un valor no vacío.')

    @api.constrains('strCodigo')
    def _check_strCodigo_longitud(self):
        for record in self:
            if len(record.strCodigo or "") > 64:
                raise ValidationError('Código: no puede superar 64 caracteres.')

    @api.constrains('strDescripcion')
    def _check_strDescripcion_vacio(self):
        for record in self:
            if not (record.strDescripcion or "").strip():
                raise ValidationError('Descripción: introduce un valor no vacío.')

    @api.constrains('strDescripcion')
    def _check_strDescripcion_longitud(self):
        for record in self:
            if len(record.strDescripcion or "") > 4000:
                raise ValidationError('Descripción: no puede superar 4000 caracteres.')

    @api.constrains('recurso_id')
    def _check_recurso_id_existente(self):
        for record in self:
            if not record.recurso_id or not record.recurso_id.exists():
                raise ValidationError('Recurso: selecciona un registro existente.')

    @api.onchange('strCodigo')
    def _onchange_normalizar_strCodigo(self):
        for record in self:
            if record.strCodigo:
                record.strCodigo = record.strCodigo.strip().upper()

    @api.onchange('strDescripcion')
    def _onchange_normalizar_strDescripcion(self):
        for record in self:
            if record.strDescripcion:
                record.strDescripcion = record.strDescripcion.strip()

    def action_ver_indisponibilidades(self):
        self.ensure_one()
        return {'type': 'ir.actions.act_window', 'name': 'Ver indisponibilidades',
                'res_model': 'upopark.indisponibilidad', 'view_mode': 'list,form', 'views': [(False, 'list'), (False, 'form')], 'domain': [('recurso_id', '=', self.recurso_id.id)]}
