import { Injectable } from '@angular/core';
import { CanActivate, Router } from '@angular/router';

@Injectable({ providedIn: 'root' })
export class AdminGuard implements CanActivate {
  constructor(private router: Router) {}

  canActivate(): boolean {
    const user = localStorage.getItem('user');
    if (user && JSON.parse(user).rol === 'admin') {
      return true;
    }
    this.router.navigate(['/productos']);
    return false;
  }
}
