import { Component, OnInit } from "@angular/core";
import { ProductoService } from "../../services/producto.service";
import { CartService } from "../../services/cart.service";
import { AuthService } from "../../services/auth.service";
import { FormBuilder, FormGroup, Validators } from "@angular/forms";

@Component({
  selector: "app-productos",
  template: `
    <h2>Catálogo de Productos</h2>

    <!-- Formulario admin: crear producto -->
    <div class="card" *ngIf="isAdmin">
      <h3>{{ editando ? "Editar Producto" : "Nuevo Producto" }}</h3>
      <form
        [formGroup]="form"
        (ngSubmit)="guardarProducto()"
        style="display:grid;grid-template-columns:1fr 1fr;gap:12px;"
      >
        <div>
          <label>Nombre</label>
          <input
            formControlName="nombre"
            style="width:100%;padding:6px;border:1px solid #ccc;border-radius:4px;"
          />
        </div>
        <div>
          <label>Categoría</label>
          <input
            formControlName="categoria"
            style="width:100%;padding:6px;border:1px solid #ccc;border-radius:4px;"
          />
        </div>
        <div>
          <label>Precio</label>
          <input
            type="number"
            formControlName="precio"
            style="width:100%;padding:6px;border:1px solid #ccc;border-radius:4px;"
          />
        </div>
        <div>
          <label>Stock</label>
          <input
            type="number"
            formControlName="stock"
            style="width:100%;padding:6px;border:1px solid #ccc;border-radius:4px;"
          />
        </div>
        <div style="grid-column:span 2;">
          <label>Descripción</label>
          <textarea
            formControlName="descripcion"
            style="width:100%;padding:6px;border:1px solid #ccc;border-radius:4px;"
          ></textarea>
        </div>
        <div style="grid-column:span 2;">
          <button
            type="submit"
            class="btn btn-success"
            [disabled]="form.invalid"
          >
            {{ editando ? "Actualizar" : "Crear" }}
          </button>
          <button
            type="button"
            class="btn btn-danger"
            style="margin-left:8px;"
            *ngIf="editando"
            (click)="cancelarEdicion()"
          >
            Cancelar
          </button>
        </div>
      </form>
    </div>

    <!-- Mensaje Toast Flotante -->
    <div
      *ngIf="mensaje"
      style="position: fixed; top: 20px; right: 20px; background: #28a745; color: white; padding: 12px 24px; border-radius: 8px; box-shadow: 0 4px 12px rgba(0,0,0,0.15); z-index: 1000; animation: slideIn 0.3s ease-out;"
    >
      {{ mensaje }}
    </div>

    <!-- Listado -->
    <div
      style="display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:16px;margin-top:16px;"
    >
      <div class="card" *ngFor="let p of productos">
        <h3>{{ p.nombre }}</h3>
        <p style="color:#666;font-size:13px;">{{ p.categoria }}</p>
        <p>{{ p.descripcion }}</p>
        <p style="font-size:18px;font-weight:bold;color:#007bff;">
          \${{ p.precio }}
        </p>
        <p style="font-size:13px;">Stock: {{ p.stock }}</p>
        <div style="display:flex;gap:8px;margin-top:10px;flex-wrap:wrap;">
          <button class="btn btn-primary" (click)="agregarAlCarrito(p.id)">
            🛒 Agregar
          </button>
          <button
            class="btn btn-success"
            *ngIf="isAdmin"
            (click)="editar(p)"
            style="font-size:12px;"
          >
            ✏️ Editar
          </button>
          <button
            class="btn btn-danger"
            *ngIf="isAdmin"
            (click)="eliminar(p.id)"
            style="font-size:12px;"
          >
            🗑️ Eliminar
          </button>
        </div>
      </div>
    </div>
  `,
  styles: [
    `
      @keyframes slideIn {
        from {
          transform: translateX(100%);
          opacity: 0;
        }
        to {
          transform: translateX(0);
          opacity: 1;
        }
      }
    `,
  ],
})
export class ProductosComponent implements OnInit {
  productos: any[] = [];
  isAdmin = false;
  editando: any = null;
  mensaje = "";
  form: FormGroup;

  constructor(
    private productoService: ProductoService,
    private cartService: CartService,
    private authService: AuthService,
    private fb: FormBuilder,
  ) {
    this.form = this.fb.group({
      nombre: ["", Validators.required],
      descripcion: [""],
      precio: [0, [Validators.required, Validators.min(0.01)]],
      stock: [0, [Validators.required, Validators.min(0)]],
      categoria: [""],
      imagen_url: [""],
    });
  }

  ngOnInit(): void {
    this.isAdmin = this.authService.isAdmin();
    this.cargar();
  }

  cargar(): void {
    this.productoService
      .getProductos()
      .subscribe((data) => (this.productos = data));
  }

  agregarAlCarrito(id: number): void {
    this.cartService.addItem(id, 1).subscribe({
      next: () => {
        this.mensaje = "Producto agregado al carrito ✓";
        setTimeout(() => (this.mensaje = ""), 2000);
      },
      error: (e) => alert(e.error?.detail || "Error"),
    });
  }

  editar(p: any): void {
    this.editando = p;
    this.form.patchValue(p);
  }

  cancelarEdicion(): void {
    this.editando = null;
    this.form.reset();
  }

  guardarProducto(): void {
    if (this.editando) {
      this.productoService
        .updateProducto(this.editando.id, this.form.value)
        .subscribe(() => {
          this.cargar();
          this.cancelarEdicion();
        });
    } else {
      this.productoService.createProducto(this.form.value).subscribe(() => {
        this.cargar();
        this.form.reset();
      });
    }
  }

  eliminar(id: number): void {
    if (confirm("¿Eliminar producto?")) {
      this.productoService.deleteProducto(id).subscribe(() => this.cargar());
    }
  }
}
