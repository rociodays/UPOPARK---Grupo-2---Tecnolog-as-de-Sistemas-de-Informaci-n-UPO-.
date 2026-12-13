from odoo import models, fields, api
from odoo.exceptions import ValidationError

class Aparcamiento(models.Model):
    _name = 'upopark.aparcamiento'
    _description = 'Uno de los aparcamientos de la Universidad'

    nombre = fields.Char(string='Nombre Aparcamiento', size=60, required=True)
    codigo = fields.Char(string='Código', size=9, required=True)
    capacidad = fields.Integer(string='Capacidad')
    activo = fields.Boolean(string='¿Parking en estado activo?', default=True)

    aparcamiento_campus = fields.Many2one('upopark.campus', string='Aparcamiento gestionado en Campus')
    aparcamiento_zona = fields.Many2one('upopark.zona', string='Aparcamiento pertenece a Zona')
    material_pavimento_id = fields.Many2one('upopark.material_pavimento', string='Material del pavimento', required=True)

    aparcamiento_plaza = fields.One2many('upopark.plaza', 'plaza_aparcamiento', string='Plazas')

    _sql_constraints = [
        ('nombre_unique', 'UNIQUE(nombre)', 'El nombre debe ser único.'),
        ('codigo_unique', 'UNIQUE(codigo)', 'El codigo debe ser único.'),
    ]

    @api.constrains('capacidad')
    def _check_capacidad(self):
        for record in self:
            if record.capacidad < 1:
                raise ValidationError('La capacidad debe ser superior a 0')

    def action_alternar_activo(self):
        #if self.activo == True:
            #self.write({'activo': False})
        #else:
            #self.write({'activo': True})  
        for record in self:
            record.write({'activo': not record.activo})

    @api.constrains('capacidad', 'aparcamiento_plaza')
    def _check_capacidad_numplazas(self):
        for record in self:
            if len(record.aparcamiento_plaza) > record.capacidad:
                raise ValidationError('El número de plazas no puede exceder la capacidad.')

    def action_print_class(self):
        self.ensure_one()
        report = self.env.ref('upopark.action_upopark_aparcamiento_report',raise_if_not_found=False)
        if not report:
            report = self.env['ir.actions.report'].search(
                [('report_name','=','upopark.upopark_aparcamiento_template')], limit=1
            )
        
        if not report:
            from odoo.exceptions import UserError
            raise UserError(
                "No se encontró la accion del informe 'upopark.action_upopark_aparcamiento_report' "
                "ni un reporte con report_name='upopark.upopark_aparcamiento_template'."
            )
        
        return report.report_action(self)