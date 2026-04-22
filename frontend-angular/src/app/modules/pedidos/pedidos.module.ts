import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule, Routes } from '@angular/router';
import { PedidosComponent } from './pedidos.component';

const routes: Routes = [{ path: '', component: PedidosComponent }];

@NgModule({
  declarations: [PedidosComponent],
  imports: [CommonModule, RouterModule.forChild(routes)]
})
export class PedidosModule {}
