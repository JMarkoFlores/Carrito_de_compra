import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../../environments/environment';

@Injectable({ providedIn: 'root' })
export class ReporteService {
  private apiUrl = `${environment.apiUrl}/reportes`;

  constructor(private http: HttpClient) {}

  getReporteOperacional(fechaInicio: string, fechaFin: string): Observable<Blob> {
    return this.http.get(`${this.apiUrl}/operacional`, {
      params: { fecha_inicio: fechaInicio, fecha_fin: fechaFin },
      responseType: 'blob'
    });
  }

  getReporteGestion(): Observable<Blob> {
    return this.http.get(`${this.apiUrl}/gestion`, { responseType: 'blob' });
  }
}
