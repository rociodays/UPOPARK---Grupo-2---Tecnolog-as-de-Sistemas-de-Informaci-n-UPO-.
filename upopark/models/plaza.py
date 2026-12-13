from odoo import models, fields, api
from odoo.exceptions import ValidationError

class Plaza(models.Model):
    _name = 'upopark.plaza'
    _description = 'Una de las plazas existentes'

    codigo = fields.Char(string='Código', size=9, required=True)
    longitud = fields.Integer(string='Longitud en metros')
    anchura = fields.Integer(string='Anchura en metros')

    plaza_bloqueo_plaza = fields.Many2one('upopark.bloqueo_plaza', string='Bloqueo que la afecta')
    plaza_aparcamiento = fields.Many2one('upopark.aparcamiento', string='Aparcamiento')
    plaza_estado_plaza = fields.Many2one('upopark.estado_plaza', string='Estado de la plaza')
    plaza_conector = fields.Many2one('upopark.conector', string='Conector')
    plaza_sensor_ocupacion = fields.Many2one('upopark.sensor_ocupacion', string='Sensor de ocupación')
    plaza_estado_conservacion = fields.Many2one('upopark.estado_conservacion_plaza', string='Estado de conservación')
    tipo_plaza_id = fields.Many2one('upopark.tipo_plaza', string='Tipo de plaza')

    _sql_constraints = [
        ('codigo_unique', 'UNIQUE(codigo)', 'El codigo debe ser único.'),
    ]

    @api.constrains('longitud', 'anchura')
    def _check_medidas(self):
        for record in self:
            if record.anchura >= record.longitud:
                raise models.ValidationError('La anchura no debería ser mayor que la longitud.')

        for record in self:
            if record.anchura <1 or record.longitud <1:
                raise models.ValidationError('Anchura y longitud deben ser mayores que 0.')
    
    @api.onchange('longitud', 'anchura')
    def onchange_medidas(self):
        resultado = {}
        if self.anchura >= self.longitud:
            resultado = {
                'value': {'anchura':self.longitud},
                'warning': {
                    'title': 'Valores incorrectos',
                    'message': 'La anchura no debería ser mayor que la longitud.'
                }
            }
            return resultado

    def btn_eliminarBloqueo(self):
        self.write({'plaza_bloqueo_plaza':[(5,)]})

    def btn_eliminarConector(self):
        self.write({'plaza_conector':[(5,)]})
        
    def action_print_class(self):
        self.ensure_one()
        report = self.env.ref('upopark.action_upopark_plaza_report',raise_if_not_found=False)
        if not report:
            report = self.env['ir.actions.report'].search(
                [('report_name','=','upopark.upopark_plaza_template')], limit=1
            )
        
        if not report:
            from odoo.exceptions import UserError
            raise UserError(
                "No se encontró la accion del informe 'upopark.action_upopark_plaza_report' "
                "ni un reporte con report_name='upopark.upopark_plaza_template'."
            )
        
        return report.report_action(self)