import { Component } from '@angular/core';

@Component({
  selector: 'app-root',
  template: `
    <nav class="navbar">
      <div class="container">
        <a routerLink="/" class="brand">🛒 Shopping Cart</a>
        <div class="nav-links">
          <a routerLink="/productos" routerLinkActive="active">Productos</a>
          <a routerLink="/carrito"   routerLinkActive="active">Carrito</a>
          <a routerLink="/pedidos"   routerLinkActive="active">Pedidos</a>
          <a routerLink="/reportes"  routerLinkActive="active" *ngIf="isAdmin()">Reportes</a>
          <a routerLink="/auth/login" *ngIf="!isLoggedIn()">Login</a>
          <a href="#" (click)="logout($event)" *ngIf="isLoggedIn()">Logout</a>
        </div>
      </div>
    </nav>
    <div class="container" style="margin-top:20px">
      <router-outlet></router-outlet>
    </div>
  `,
  styles: [`
    .navbar { background:#007bff; padding:12px 0; }
    .navbar .container { display:flex; justify-content:space-between; align-items:center; }
    .brand { color:white; text-decoration:none; font-size:20px; font-weight:bold; }
    .nav-links a { color:white; text-decoration:none; margin-left:16px; }
    .nav-links a.active { text-decoration:underline; }
  `]
})
export class AppComponent {
  isLoggedIn(): boolean {
    return !!localStorage.getItem('token');
  }
  isAdmin(): boolean {
    const user = localStorage.getItem('user');
    return user ? JSON.parse(user).rol === 'admin' : false;
  }
  logout(e: Event): void {
    e.preventDefault();
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    window.location.href = '/auth/login';
  }
}
