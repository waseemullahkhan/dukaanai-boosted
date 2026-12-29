import { apiFetch } from '@/services/apiFetch';
import { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Textarea } from '@/components/ui/textarea';
import { Badge } from '@/components/ui/badge';
import { Search, Plus, Edit, Trash2, Package, Sparkles } from 'lucide-react';
import { env } from '@/config/env';
import { AIStatusBadge } from '@/components/ai/AIStatusBadge';

interface Product {
  id: string;
  title?: string;
  name?: string;
  sku: string;
  price: number;
  unit_cost: number;
  stock_quantity: number;
  status: string;
  category: string;
  description?: string;
}

export function ProductStudioPage() {
  const [products, setProducts] = useState<Product[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [filterCategory, setFilterCategory] = useState('');
  const [filterStatus, setFilterStatus] = useState('');
  
  const [isEditing, setIsEditing] = useState(false);
  const [editingId, setEditingId] = useState<string | null>(null);
  const [editForm, setEditForm] = useState({
    name: '', sku: '', category: '', price: 0, unit_cost: 0, stock_quantity: 0, description: ''
  });

  const [aiLoading, setAiLoading] = useState(false);

  useEffect(() => {
    fetchProducts();
  }, []);

  const fetchProducts = async () => {
    try {
      setLoading(true);
      const res = await apiFetch(`${env.apiBaseUrl}/api/products?limit=50`);
      const data = await res.json();
      setProducts(data.data?.items || []);
    } catch (error) {
      console.error('Failed to fetch products:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (id: string) => {
    if (!window.confirm('Are you sure you want to delete this product?')) return;
    try {
      await apiFetch(`${env.apiBaseUrl}/api/products/${id}`, { method: 'DELETE' });
      fetchProducts();
    } catch (error) {
      console.error('Failed to delete', error);
    }
  };

  const handleSave = async () => {
    try {
      const url = editingId 
        ? `${env.apiBaseUrl}/api/products/${editingId}` 
        : `${env.apiBaseUrl}/api/products`;
      const method = editingId ? 'PUT' : 'POST';
      
      await apiFetch(url, {
        method,
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(editForm),
      });
      setIsEditing(false);
      fetchProducts();
    } catch (error) {
      console.error('Failed to save', error);
    }
  };

  const startEdit = (p?: Product) => {
    if (p) {
      setEditingId(p.id);
      setEditForm({
        name: p.name || p.title || '',
        sku: p.sku,
        category: p.category,
        price: p.price,
        unit_cost: p.unit_cost,
        stock_quantity: p.stock_quantity,
        description: p.description || ''
      });
    } else {
      setEditingId(null);
      setEditForm({ name: '', sku: '', category: '', price: 0, unit_cost: 0, stock_quantity: 0, description: '' });
    }
    setIsEditing(true);
  };

  const generateAI = async () => {
    try {
      setAiLoading(true);
      const res = await apiFetch(`${env.apiBaseUrl}/api/ai/product-description`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          name: editForm.name || 'New Product',
          category: editForm.category || 'General',
          features: [],
          tone: 'professional'
        }),
      });
      const data = await res.json();
      if (data.data?.generated_description) {
        setEditForm({ ...editForm, description: data.data.generated_description });
      }
    } catch (error) {
      console.error('Failed to generate AI description:', error);
    } finally {
      setAiLoading(false);
    }
  };

  const filteredProducts = products.filter(p => {
    const pName = p.name || p.title || '';
    const matchesSearch = pName.toLowerCase().includes(search.toLowerCase()) || p.sku.toLowerCase().includes(search.toLowerCase());
    const matchesCategory = filterCategory ? p.category === filterCategory : true;
    const matchesStatus = filterStatus ? p.status === filterStatus : true;
    return matchesSearch && matchesCategory && matchesStatus;
  });

  const categories = Array.from(new Set(products.map(p => p.category).filter(Boolean)));

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Product AI Studio</h1>
          <p className="text-muted-foreground">Manage your catalog and optimize listings.</p>
        </div>
        <div className="flex items-center gap-4">
          <AIStatusBadge />
          {!isEditing && (
            <Button onClick={() => startEdit()}>
              <Plus className="mr-2 h-4 w-4" /> Add Product
            </Button>
          )}
        </div>
      </div>

      {isEditing ? (
        <Card>
          <CardHeader>
            <CardTitle>{editingId ? 'Edit Product' : 'Add Product'}</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="grid grid-cols-2 gap-4">
              <div className="space-y-2 col-span-2 md:col-span-1">
                <label className="text-sm">Name</label>
                <Input value={editForm.name} onChange={e => setEditForm({...editForm, name: e.target.value})} />
              </div>
              <div className="space-y-2 col-span-2 md:col-span-1">
                <label className="text-sm">Category</label>
                <Input value={editForm.category} onChange={e => setEditForm({...editForm, category: e.target.value})} />
              </div>
              <div className="space-y-2 col-span-2 md:col-span-1">
                <label className="text-sm">SKU</label>
                <Input value={editForm.sku} onChange={e => setEditForm({...editForm, sku: e.target.value})} />
              </div>
              <div className="space-y-2 col-span-2 md:col-span-1">
                <label className="text-sm">Stock Quantity</label>
                <Input type="number" value={editForm.stock_quantity} onChange={e => setEditForm({...editForm, stock_quantity: parseInt(e.target.value) || 0})} />
              </div>
              <div className="space-y-2 col-span-2 md:col-span-1">
                <label className="text-sm">Price</label>
                <Input type="number" value={editForm.price} onChange={e => setEditForm({...editForm, price: parseFloat(e.target.value) || 0})} />
              </div>
              <div className="space-y-2 col-span-2 md:col-span-1">
                <label className="text-sm">Unit Cost</label>
                <Input type="number" value={editForm.unit_cost} onChange={e => setEditForm({...editForm, unit_cost: parseFloat(e.target.value) || 0})} />
              </div>
              <div className="space-y-2 col-span-2">
                <div className="flex justify-between items-center mb-2">
                  <label className="text-sm">Description</label>
                  <Button variant="outline" size="sm" onClick={generateAI} disabled={aiLoading || !editForm.name}>
                    {aiLoading ? <Sparkles className="mr-2 h-3 w-3 animate-spin" /> : <Sparkles className="mr-2 h-3 w-3" />}
                    AI Enhance
                  </Button>
                </div>
                <Textarea rows={5} value={editForm.description} onChange={e => setEditForm({...editForm, description: e.target.value})} />
              </div>
            </div>
            <div className="flex gap-2 pt-4">
              <Button onClick={handleSave}>Save</Button>
              <Button variant="outline" onClick={() => setIsEditing(false)}>Cancel</Button>
            </div>
          </CardContent>
        </Card>
      ) : (
        <Card>
          <CardHeader>
            <CardTitle>Product Catalog</CardTitle>
            <CardDescription>View and manage your store's products.</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="flex flex-wrap items-center gap-4 mb-6">
              <div className="relative flex-1 min-w-[200px] max-w-sm">
                <Search className="absolute left-2.5 top-2.5 h-4 w-4 text-muted-foreground" />
                <Input
                  type="search"
                  placeholder="Search products or SKUs..."
                  className="pl-8"
                  value={search}
                  onChange={(e) => setSearch(e.target.value)}
                />
              </div>
              <select 
                className="flex h-10 w-[150px] items-center justify-between rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background placeholder:text-muted-foreground focus:outline-none focus:ring-2 focus:ring-ring focus:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-50"
                value={filterCategory}
                onChange={(e) => setFilterCategory(e.target.value)}
              >
                <option value="">All Categories</option>
                {categories.map(c => <option key={c} value={c}>{c}</option>)}
              </select>
              <select 
                className="flex h-10 w-[150px] items-center justify-between rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background placeholder:text-muted-foreground focus:outline-none focus:ring-2 focus:ring-ring focus:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-50"
                value={filterStatus}
                onChange={(e) => setFilterStatus(e.target.value)}
              >
                <option value="">All Statuses</option>
                <option value="active">Active</option>
                <option value="draft">Draft</option>
                <option value="archived">Archived</option>
              </select>
            </div>

            {loading ? (
              <div className="py-12 text-center text-muted-foreground">Loading products...</div>
            ) : filteredProducts.length === 0 ? (
              <div className="py-12 text-center text-muted-foreground flex flex-col items-center">
                <Package className="h-12 w-12 mb-4 text-muted-foreground/50" />
                <p>No products found.</p>
              </div>
            ) : (
              <div className="border rounded-md overflow-x-auto">
                <table className="w-full text-sm text-left">
                  <thead className="text-xs text-muted-foreground uppercase bg-muted/50 border-b">
                    <tr>
                      <th className="px-4 py-3 font-medium">Product</th>
                      <th className="px-4 py-3 font-medium">SKU</th>
                      <th className="px-4 py-3 font-medium">Price</th>
                      <th className="px-4 py-3 font-medium">Inventory</th>
                      <th className="px-4 py-3 font-medium">Status</th>
                      <th className="px-4 py-3 font-medium text-right">Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    {filteredProducts.map((product) => (
                      <tr key={product.id} className="border-b last:border-0 hover:bg-muted/50 transition-colors">
                        <td className="px-4 py-3 font-medium">{product.name || product.title}</td>
                        <td className="px-4 py-3 text-muted-foreground">{product.sku}</td>
                        <td className="px-4 py-3">${product.price?.toFixed(2) || '0.00'}</td>
                        <td className="px-4 py-3">{product.stock_quantity} in stock</td>
                        <td className="px-4 py-3">
                          <Badge variant={product.status === 'active' ? 'default' : 'secondary'}>
                            {product.status}
                          </Badge>
                        </td>
                        <td className="px-4 py-3 text-right">
                          <Button variant="ghost" size="icon" className="h-8 w-8" onClick={() => startEdit(product)}>
                            <Edit className="h-4 w-4" />
                          </Button>
                          <Button variant="ghost" size="icon" className="h-8 w-8 text-destructive" onClick={() => handleDelete(product.id)}>
                            <Trash2 className="h-4 w-4" />
                          </Button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </CardContent>
        </Card>
      )}
    </div>
  );
}