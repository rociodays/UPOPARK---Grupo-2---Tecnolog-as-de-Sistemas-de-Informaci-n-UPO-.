from odoo import models, fields, api
from odoo.exceptions import ValidationError


class PuntoAcceso(models.Model):
    _name = 'upopark.punto_acceso'
    _description = 'Punto de Acceso Físico'

    name = fields.Char(string='Código de Barrera/Acceso', required=True)
    ubicacion = fields.Char(string='Ubicación', required=True)
    tipo = fields.Selection(
        [('vehiculo', 'Barrera Vehículos'), ('peatonal', 'Torno Peatonal')],
        string='Tipo',
        required=True,
        default='vehiculo'
    )
    
    estado_punto_acceso_id = fields.Many2one('upopark.estado_punto_acceso', string='Estado del Punto de Acceso')
    estancia_entrada_ids = fields.One2many('upopark.estancia', 'punto_acceso_entrada_id', string='Estancias que entran aquí')
    estancia_salida_ids = fields.One2many('upopark.estancia', 'punto_acceso_salida_id', string='Estancias que salen aquí')

    permiso_ids = fields.One2many('upopark.permiso_acceso', 'punto_acceso_id', string='Permisos Vinculados')

    num_permisos = fields.Integer(string='Nº Permisos Vinculados', compute='_compute_num_permisos', store=True)

    _sql_constraints = [
        ('name_uniq', 'UNIQUE(name)', 'El código del punto de acceso ya está registrado.'),
    ]

    @api.depends('permiso_ids')
    def _compute_num_permisos(self):
        for record in self:
            record.num_permisos = len(record.permiso_ids)

    @api.onchange('name')
    def _onchange_name(self):
        if self.name:
            self.name = self.name.strip().upper()

    @api.onchange('tipo')
    def _onchange_tipo(self):
        if self.tipo and not self.ubicacion:
            self.ubicacion = 'Acceso Vehículos - ' if self.tipo == 'vehiculo' else 'Acceso Peatonal - '

    @api.constrains('name')
    def _check_codigo_acceso(self):
        for record in self:
            if record.name and len(record.name.strip()) < 3:
                raise ValidationError('El código del punto de acceso debe tener al menos 3 caracteres.')