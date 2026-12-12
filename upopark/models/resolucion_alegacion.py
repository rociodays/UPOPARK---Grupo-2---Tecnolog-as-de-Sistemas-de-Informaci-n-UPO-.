from odoo import models, fields, api
from odoo.exceptions import ValidationError

class ResolucionAlegacion(models.Model):
    _name = 'upopark.resolucion_alegacion'
    _description = 'Resolución de Alegación'
    _rec_name = 'administrador_responsable'

    fecha_resolucion = fields.Datetime(string='Fecha de resolucion', required=True, default=fields.Datetime.now)
    dictamen_final = fields.Selection(
        [('estimada','Estimada (Multa anulada)'), ('desestimada', 'Desestimada (Multa mantenida)')],
        string="Dictamen final", required=True, default='desestimada')
    administrador_responsable = fields.Char(string='Administrador responsable', required=True)

    alegacion_id = fields.Many2one('upopark.alegacion', string='Alegacion', required=True)

    _sql_constraints = [('alegacion_uniq', 'unique(alegacion_id)', 'Ya existe una resolución para esa alegación.')]

    @api.constrains('administrador_responsable')
    def _check_administrador(self):
        for rec in self:
            if rec.administrador_responsable and len(rec.administrador_responsable.strip()) < 4:
                raise ValidationError('El nombre del administrador responsable debe tener al menos 4 caracteres.')

    @api.constrains('fecha_resolucion')
    def _check_fecha_resolucion(self):
        for rec in self:
            if rec.fecha_resolucion and rec.fecha_resolucion > fields.Datetime.now():
                raise ValidationError('La fecha de resolución no puede ser futura.')

    @api.constrains('alegacion_id')
    def _check_alegacion_valida(self):
        for rec in self:
            if not rec.alegacion_id:
                raise ValidationError('Debe seleccionar una alegación para resolverla.')

    @api.constrains('dictamen_final', 'administrador_responsable')
    def _check_dictamen_responsable(self):
        for rec in self:
            if rec.dictamen_final == 'estimada' and not rec.administrador_responsable:
                raise ValidationError('Para estimar una alegación debe constar un administrador responsable.')

    @api.onchange('alegacion_id')
    def _onchange_alegacion_id(self):
        if self.alegacion_id and not self.administrador_responsable:
            self.administrador_responsable = self.env.user.name

    @api.onchange('dictamen_final')
    def _onchange_dictamen_final(self):
        if self.dictamen_final == 'estimada':
            self.fecha_resolucion = fields.Datetime.now()

    def action_aplicar_dictamen(self):
        for rec in self:
            rec.alegacion_id.write({'estado': 'resuelta'})

    def action_estimar_y_resolver(self):
        for rec in self:
            rec.write({
                'dictamen_final': 'estimada',
                'fecha_resolucion': fields.Datetime.now(),
            })
            rec.alegacion_id.write({'estado': 'resuelta'})

    def action_desestimar_y_resolver(self):
        for rec in self:
            rec.write({
                'dictamen_final': 'desestimada',
                'fecha_resolucion': fields.Datetime.now(),
            })
            rec.alegacion_id.write({'estado': 'resuelta'})