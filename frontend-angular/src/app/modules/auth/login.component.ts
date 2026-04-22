import { Component } from '@angular/core';
import { FormBuilder, FormGroup, Validators } from '@angular/forms';
import { Router } from '@angular/router';
import { AuthService } from '../../services/auth.service';

@Component({
  selector: 'app-login',
  template: `
    <div class="card" style="max-width:400px;margin:60px auto;">
      <h2 style="margin-bottom:20px;">Iniciar Sesión</h2>
      <form [formGroup]="form" (ngSubmit)="onSubmit()">
        <div style="margin-bottom:12px;">
          <label>Email</label>
          <input type="email" formControlName="email"
            style="display:block;width:100%;padding:8px;margin-top:4px;border:1px solid #ccc;border-radius:4px;">
        </div>
        <div style="margin-bottom:16px;">
          <label>Contraseña</label>
          <input type="password" formControlName="password"
            style="display:block;width:100%;padding:8px;margin-top:4px;border:1px solid #ccc;border-radius:4px;">
        </div>
        <p *ngIf="error" style="color:red;margin-bottom:12px;">{{ error }}</p>
        <button type="submit" class="btn btn-primary" [disabled]="form.invalid || loading">
          {{ loading ? 'Ingresando...' : 'Ingresar' }}
        </button>
        <p style="margin-top:12px;">
          ¿No tienes cuenta? <a routerLink="/auth/register">Regístrate</a>
        </p>
      </form>
    </div>
  `
})
export class LoginComponent {
  form: FormGroup;
  error = '';
  loading = false;

  constructor(private fb: FormBuilder, private authService: AuthService, private router: Router) {
    this.form = this.fb.group({
      email:    ['', [Validators.required, Validators.email]],
      password: ['', Validators.required]
    });
  }

  onSubmit(): void {
    if (this.form.invalid) return;
    this.loading = true;
    this.error = '';
    const { email, password } = this.form.value;
    this.authService.login(email, password).subscribe({
      next: () => this.router.navigate(['/productos']),
      error: () => { this.error = 'Credenciales incorrectas'; this.loading = false; }
    });
  }
}
