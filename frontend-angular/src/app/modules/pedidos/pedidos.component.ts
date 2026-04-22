import { Component, OnInit } from '@angular/core';
import { PedidoService } from '../../services/pedido.service';

@Component({
  selector: 'app-pedidos',
  template: `
    <h2>Mis Pedidos</h2>

    <div *ngIf="pedidos.length === 0" class="card">
      <p>No tienes pedidos aún. <a routerLink="/productos">Ir a productos</a></p>
    </div>

    <div class="card" *ngFor="let pedido of pedidos" style="margin-bottom:12px;">
      <div style="display:flex;justify-content:space-between;align-items:center;">
        <div>
          <strong>Pedido #{{ pedido.id }}</strong>
          <span style="margin-left:12px;color:#666;font-size:13px;">{{ pedido.fecha | date:'dd/MM/yyyy HH:mm' }}</span>
        </div>
        <div>
          <span style="background:#28a745;color:white;padding:4px 10px;border-radius:12px;font-size:12px;">
            {{ pedido.estado }}
          </span>
          <strong style="margin-left:16px;font-size:18px;">\${{ pedido.total | number:'1.2-2' }}</strong>
        </div>
      </div>
      <hr style="margin:10px 0;">
      <div *ngFor="let item of pedido.items" style="font-size:14px;padding:2px 0;">
        {{ item.nombre }} × {{ item.cantidad }} — \${{ item.subtotal | number:'1.2-2' }}
      </div>
    </div>
  `
})
export class PedidosComponent implements OnInit {
  pedidos: any[] = [];

  constructor(private pedidoService: PedidoService) {}

  ngOnInit(): void {
    this.pedidoService.getPedidos().subscribe(data => this.pedidos = data);
  }
}
