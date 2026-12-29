export type PeriodKey = '7d' | '30d' | '6m' | '1y';
export type ProductStatus = 'active' | 'low_stock' | 'draft' | 'out_of_stock';
export type TrendDirection = 'up' | 'down' | 'neutral';
export type ActivityType = 'order' | 'product' | 'inventory' | 'milestone';
export type InsightImpact = 'high' | 'medium' | 'low';

export interface ResponseMeta {
  timestamp: string;
  is_sample_data: boolean;
  data_notice: string;
  api_version: string;
  total?: number;
  filtered?: number;
}

export interface ApiSuccessResponse<T> {
  success: true;
  data: T;
  meta: ResponseMeta;
}

export interface ApiErrorBody {
  success: false;
  error: {
    code: string;
    message: string;
    status: number;
    details?: unknown;
  };
  meta: {
    timestamp: string;
    is_sample_data: boolean;
  };
}

export interface HealthStatus {
  status: string;
  service: string;
  version: string;
  environment: string;
  data_mode: string;
  ai_connected: boolean;
  timestamp: string;
}

export interface Product {
  id: string;
  sku: string;
  name: string;
  category: string;
  price: number;
  unit_cost: number;
  stock_quantity: number;
  units_sold: number;
  revenue: number;
  margin_percent: number;
  status: ProductStatus;
  rating: number;
  trend_percent: number;
  is_sample_data: boolean;
}

export interface ProductListPayload {
  items: Product[];
  total_count: number;
  filtered_count: number;
  categories: string[];
  applied_search?: string | null;
  applied_category?: string | null;
  applied_status?: string | null;
}

export interface KpiMetric {
  id: string;
  label: string;
  value: number;
  formatted_value: string;
  change_percent: number;
  change_label: string;
  trend: TrendDirection;
  subtitle: string;
}

export interface RevenuePoint {
  label: string;
  revenue: number;
  estimated_profit: number;
  orders: number;
}

export interface ActivityItem {
  id: string;
  type: ActivityType;
  title: string;
  description: string;
  timestamp_label: string;
  amount_label?: string | null;
}

export interface SampleInsight {
  id: string;
  category: string;
  title: string;
  summary: string;
  impact: InsightImpact;
  suggested_area: string;
  is_sample_preview: boolean;
}

export interface NotificationItem {
  id: string;
  title: string;
  description: string;
  time_label: string;
  read: boolean;
}

export interface DashboardSummary {
  selected_period: PeriodKey;
  available_periods: PeriodKey[];
  currency: string;
  currency_symbol: string;
  kpis: KpiMetric[];
  revenue_series: RevenuePoint[];
  top_products: Product[];
  recent_activity: ActivityItem[];
  sample_insights: SampleInsight[];
  sample_notifications: NotificationItem[];
  phase_notice: string;
}

export interface BusinessProfile {
  merchant_name: string;
  owner_initials: string;
  business_name: string;
  tagline: string;
  industry: string;
  business_type: string;
  location: string;
  email: string;
  currency: string;
  currency_symbol: string;
  timezone: string;
  plan_label: string;
  store_status: string;
  onboarding_phase: string;
  goals: string[];
  connected_integrations: string[];
  is_sample_profile: boolean;
}

export interface UserBusinessMembership {
  id: string;
  firebase_uid: string;
  business_id: string;
  role: 'owner' | 'admin' | 'member';
  status: 'active' | 'suspended' | 'invited';
  joined_at: string;
  business: BusinessProfile;
}
