import { Component, OnInit } from '@angular/core';
import { CartService } from '../../services/cart.service';
import { Router } from '@angular/router';

@Component({
  selector: 'app-carrito',
  template: `
    <h2>Mi Carrito</h2>

    <div *ngIf="carrito && carrito.items.length === 0" class="card">
      <p>Tu carrito está vacío. <a routerLink="/productos">Ver productos</a></p>
    </div>

    <div *ngIf="carrito && carrito.items.length > 0">
      <table style="width:100%;border-collapse:collapse;background:white;border-radius:8px;overflow:hidden;box-shadow:0 2px 4px rgba(0,0,0,.1);">
        <thead style="background:#007bff;color:white;">
          <tr>
            <th style="padding:12px;text-align:left;">Producto</th>
            <th style="padding:12px;text-align:center;">Cantidad</th>
            <th style="padding:12px;text-align:right;">Precio Unit.</th>
            <th style="padding:12px;text-align:right;">Subtotal</th>
            <th style="padding:12px;text-align:center;">Acción</th>
          </tr>
        </thead>
        <tbody>
          <tr *ngFor="let item of carrito.items" style="border-bottom:1px solid #eee;">
            <td style="padding:12px;">{{ item.nombre }}</td>
            <td style="padding:12px;text-align:center;">
              <button (click)="cambiarCantidad(item, -1)" style="padding:2px 8px;cursor:pointer;">-</button>
              {{ item.cantidad }}
              <button (click)="cambiarCantidad(item, 1)"  style="padding:2px 8px;cursor:pointer;margin-left:4px;">+</button>
            </td>
            <td style="padding:12px;text-align:right;">\${{ item.precio_unitario | number:'1.2-2' }}</td>
            <td style="padding:12px;text-align:right;">\${{ item.subtotal | number:'1.2-2' }}</td>
            <td style="padding:12px;text-align:center;">
              <button class="btn btn-danger" (click)="eliminar(item.id)" style="font-size:12px;">Eliminar</button>
            </td>
          </tr>
        </tbody>
        <tfoot>
          <tr style="background:#f8f9fa;font-weight:bold;">
            <td colspan="3" style="padding:12px;text-align:right;">TOTAL:</td>
            <td style="padding:12px;text-align:right;">\${{ carrito.total | number:'1.2-2' }}</td>
            <td></td>
          </tr>
        </tfoot>
      </table>

      <div style="margin-top:16px;text-align:right;">
        <button class="btn btn-success" (click)="checkout()" [disabled]="procesando" style="font-size:16px;padding:12px 24px;">
          {{ procesando ? 'Procesando...' : '✅ Confirmar Compra' }}
        </button>
      </div>
    </div>

    <p *ngIf="mensaje" style="color:green;margin-top:12px;font-weight:bold;">{{ mensaje }}</p>
    <p *ngIf="error"   style="color:red;margin-top:12px;">{{ error }}</p>
  `
})
export class CarritoComponent implements OnInit {
  carrito: any = null;
  procesando = false;
  mensaje = '';
  error = '';

  constructor(private cartService: CartService, private router: Router) {}

  ngOnInit(): void { this.cargar(); }

  cargar(): void {
    this.cartService.getCart().subscribe(data => this.carrito = data);
  }

  cambiarCantidad(item: any, delta: number): void {
    const nueva = item.cantidad + delta;
    if (nueva <= 0) {
      this.eliminar(item.id);
    } else {
      this.cartService.updateItem(item.id, nueva).subscribe(() => this.cargar());
    }
  }

  eliminar(itemId: number): void {
    this.cartService.removeItem(itemId).subscribe(() => this.cargar());
  }

  checkout(): void {
    this.procesando = true;
    this.error = '';
    this.cartService.checkout().subscribe({
      next: () => {
        this.mensaje = '¡Compra realizada con éxito!';
        setTimeout(() => this.router.navigate(['/pedidos']), 1500);
      },
      error: (e) => {
        this.error = e.error?.detail || 'Error al procesar la compra';
        this.procesando = false;
      }
    });
  }
}
