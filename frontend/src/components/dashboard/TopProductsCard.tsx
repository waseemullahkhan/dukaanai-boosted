import { ArrowUpRight, ArrowDownRight } from 'lucide-react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { formatCurrency, formatPercent } from '@/lib/utils';
import type { Product, ProductStatus } from '@/types/api';

interface TopProductsCardProps {
  products: Product[];
  currencySymbol?: string;
}

const STATUS_BADGE: Record<ProductStatus, { label: string; variant: 'success' | 'warning' | 'danger' | 'secondary' }> = {
  active: { label: 'In Stock', variant: 'success' },
  low_stock: { label: 'Low Stock', variant: 'warning' },
  out_of_stock: { label: 'Out of Stock', variant: 'danger' },
  draft: { label: 'Draft', variant: 'secondary' },
};

export function TopProductsCard({ products, currencySymbol = '$' }: TopProductsCardProps) {
  return (
    <Card className="flex h-full flex-col overflow-hidden">
      <CardHeader className="flex flex-row items-start justify-between gap-2">
        <div>
          <CardTitle>Top-Performing Products</CardTitle>
          <CardDescription className="mt-1">
            Ranked by simulated revenue from GET /api/products
          </CardDescription>
        </div>
        <Badge variant="sample" className="shrink-0 text-[10px]">
          Sample Catalog
        </Badge>
      </CardHeader>

      <CardContent className="p-0">
        <div className="overflow-x-auto">
          <table className="w-full min-w-[600px] border-collapse text-left text-sm">
            <thead>
              <tr className="border-y border-border bg-muted/40 text-[11px] font-semibold uppercase tracking-wider text-muted-foreground">
                <th className="px-5 py-2.5">Product</th>
                <th className="px-4 py-2.5">Status</th>
                <th className="px-4 py-2.5 text-right">Units Sold</th>
                <th className="px-4 py-2.5 text-right">Margin</th>
                <th className="px-5 py-2.5 text-right">Revenue</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border">
              {products.map((product) => {
                const statusInfo = STATUS_BADGE[product.status] ?? STATUS_BADGE.active;
                const positive = product.trend_percent >= 0;
                return (
                  <tr
                    key={product.id}
                    className="transition-colors hover:bg-muted/30"
                  >
                    <td className="px-5 py-3">
                      <div className="font-medium text-foreground">{product.name}</div>
                      <div className="mt-0.5 text-[11px] text-muted-foreground">
                        {product.category} · {product.sku}
                      </div>
                    </td>
                    <td className="px-4 py-3">
                      <Badge variant={statusInfo.variant}>{statusInfo.label}</Badge>
                    </td>
                    <td className="px-4 py-3 text-right font-medium tabular-nums text-foreground">
                      {product.units_sold.toLocaleString()}
                    </td>
                    <td className="px-4 py-3 text-right tabular-nums text-muted-foreground">
                      {product.margin_percent.toFixed(1)}%
                    </td>
                    <td className="px-5 py-3 text-right">
                      <div className="font-semibold tabular-nums text-foreground">
                        {formatCurrency(product.revenue, currencySymbol)}
                      </div>
                      <div
                        className={`inline-flex items-center justify-end gap-0.5 text-[11px] font-medium ${
                          positive
                            ? 'text-emerald-600 dark:text-emerald-400'
                            : 'text-rose-600 dark:text-rose-400'
                        }`}
                      >
                        {positive ? (
                          <ArrowUpRight className="h-3 w-3" />
                        ) : (
                          <ArrowDownRight className="h-3 w-3" />
                        )}
                        {formatPercent(product.trend_percent)}
                      </div>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </CardContent>
    </Card>
  );
}
