import { Component } from '@angular/core';
import { ReporteService } from '../../services/reporte.service';

@Component({
  selector: 'app-reportes',
  template: `
    <h2>Reportes (Admin)</h2>

    <div class="card" style="margin-bottom:16px;">
      <h3>Reporte Operacional</h3>
      <p style="color:#666;font-size:13px;margin-bottom:12px;">
        Listado de pedidos por rango de fechas con detalle de productos vendidos.
      </p>
      <div style="display:flex;gap:12px;align-items:center;flex-wrap:wrap;">
        <div>
          <label>Fecha inicio</label>
          <input type="date" [(ngModel)]="fechaInicio"
            style="display:block;padding:6px;border:1px solid #ccc;border-radius:4px;margin-top:4px;">
        </div>
        <div>
          <label>Fecha fin</label>
          <input type="date" [(ngModel)]="fechaFin"
            style="display:block;padding:6px;border:1px solid #ccc;border-radius:4px;margin-top:4px;">
        </div>
        <div style="align-self:flex-end;">
          <button class="btn btn-primary" (click)="descargarOperacional()" [disabled]="cargandoOp">
            {{ cargandoOp ? 'Generando...' : '📄 Descargar PDF' }}
          </button>
        </div>
      </div>
    </div>

    <div class="card">
      <h3>Reporte de Gestión (KPIs)</h3>
      <p style="color:#666;font-size:13px;margin-bottom:12px;">
        Indicadores de rendimiento, rentabilidad por producto y comportamiento de clientes.
      </p>
      <button class="btn btn-primary" (click)="descargarGestion()" [disabled]="cargandoGes">
        {{ cargandoGes ? 'Generando...' : '📊 Descargar PDF' }}
      </button>
    </div>

    <p *ngIf="error" style="color:red;margin-top:12px;">{{ error }}</p>
  `
})
export class ReportesComponent {
  fechaInicio = '';
  fechaFin    = '';
  cargandoOp  = false;
  cargandoGes = false;
  error       = '';

  constructor(private reporteService: ReporteService) {}

  descargarOperacional(): void {
    if (!this.fechaInicio || !this.fechaFin) {
      this.error = 'Selecciona ambas fechas';
      return;
    }
    this.cargandoOp = true;
    this.error = '';
    this.reporteService.getReporteOperacional(this.fechaInicio, this.fechaFin).subscribe({
      next: (blob) => {
        this.descargarBlob(blob, `reporte_operacional_${this.fechaInicio}_${this.fechaFin}.pdf`);
        this.cargandoOp = false;
      },
      error: () => { this.error = 'Error al generar reporte'; this.cargandoOp = false; }
    });
  }

  descargarGestion(): void {
    this.cargandoGes = true;
    this.error = '';
    this.reporteService.getReporteGestion().subscribe({
      next: (blob) => {
        this.descargarBlob(blob, 'reporte_gestion.pdf');
        this.cargandoGes = false;
      },
      error: () => { this.error = 'Error al generar reporte'; this.cargandoGes = false; }
    });
  }

  private descargarBlob(blob: Blob, nombre: string): void {
    const url = window.URL.createObjectURL(blob);
    const a   = document.createElement('a');
    a.href    = url;
    a.download = nombre;
    a.click();
    window.URL.revokeObjectURL(url);
  }
}
