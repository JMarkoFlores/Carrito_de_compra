import { Component } from "@angular/core";
import { FormBuilder, FormGroup, Validators } from "@angular/forms";
import { Router } from "@angular/router";
import { AuthService } from "../../services/auth.service";

@Component({
  selector: "app-register",
  template: `
    <div class="card" style="max-width:400px;margin:60px auto;">
      <h2 style="margin-bottom:20px;">Crear Cuenta</h2>
      <form [formGroup]="form" (ngSubmit)="onSubmit()">
        <div style="margin-bottom:12px;">
          <label>Nombre</label>
          <input
            type="text"
            formControlName="nombre"
            style="display:block;width:100%;padding:8px;margin-top:4px;border:1px solid #ccc;border-radius:4px;"
          />
        </div>
        <div style="margin-bottom:12px;">
          <label>Email</label>
          <input
            type="email"
            formControlName="email"
            style="display:block;width:100%;padding:8px;margin-top:4px;border:1px solid #ccc;border-radius:4px;"
          />
        </div>
        <div style="margin-bottom:16px;">
          <label>Contraseña</label>
          <input
            type="password"
            formControlName="password"
            style="display:block;width:100%;padding:8px;margin-top:4px;border:1px solid #ccc;border-radius:4px;"
          />
        </div>
        <p *ngIf="error" style="color:red;margin-bottom:12px;">{{ error }}</p>
        <p *ngIf="success" style="color:green;margin-bottom:12px;">
          {{ success }}
        </p>
        <button
          type="submit"
          class="btn btn-success"
          style="width: 100%; padding: 10px; cursor: pointer;"
        >
          {{ loading ? "Registrando..." : "Registrarse" }}
        </button>
        <div
          *ngIf="form.invalid && form.dirty"
          style="color: orange; font-size: 12px; margin-top: 5px;"
        >
          * Por favor rellena todos los campos correctamente (Password min 4
          caracteres)
        </div>
        <p style="margin-top:12px;">
          ¿Ya tienes cuenta? <a routerLink="/auth/login">Inicia sesión</a>
        </p>
      </form>
    </div>
  `,
})
export class RegisterComponent {
  form: FormGroup;
  error = "";
  success = "";
  loading = false;

  constructor(
    private fb: FormBuilder,
    private authService: AuthService,
    private router: Router,
  ) {
    this.form = this.fb.group({
      nombre: ["", Validators.required],
      email: ["", [Validators.required, Validators.email]],
      password: ["", [Validators.required, Validators.minLength(4)]],
    });
  }

  onSubmit(): void {
    if (this.form.invalid) {
      console.log("Formulario inválido:", this.form.errors);
      return;
    }
    console.log("Enviando datos de registro:", this.form.value);
    this.loading = true;
    this.error = "";
    this.authService.register(this.form.value).subscribe({
      next: (res) => {
        console.log("Registro exitoso:", res);
        this.success = "¡Cuenta creada! Redirigiendo...";
        setTimeout(() => this.router.navigate(["/auth/login"]), 1500);
      },
      error: (err) => {
        console.error("Error en registro:", err);
        this.error = err.error?.detail || "Error al registrar";
        this.loading = false;
      },
    });
  }
}
