import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { AuthProvider } from '@/contexts/AuthContext';
import { ProtectedRoute } from '@/components/auth/ProtectedRoute';
import { LoginPage } from '@/pages/LoginPage';
import { RegisterPage } from '@/pages/RegisterPage';
import { SelectBusinessPage } from '@/pages/SelectBusinessPage';
import { DashboardLayout } from '@/layouts/DashboardLayout';
import { OverviewPage } from '@/pages/OverviewPage';
import { PlaceholderPage } from '@/pages/PlaceholderPage';
import { SettingsPage } from '@/pages/SettingsPage';
import { ProductStudioPage } from '@/pages/ProductStudioPage';
import { MarketResearchPage } from '@/pages/MarketResearchPage';
import { ProfitCalculatorPage } from '@/pages/ProfitCalculatorPage';
import { BusinessAnalyticsPage } from '@/pages/BusinessAnalyticsPage';
import { MarketingStudioPage } from '@/pages/MarketingStudioPage';
import { CampaignManagerPage } from '@/pages/CampaignManagerPage';
import { CustomerEngagementPage } from '@/pages/CustomerEngagementPage';
import { GrowthPlannerPage } from '@/pages/GrowthPlannerPage';
import AgentCenterPage from '@/pages/AgentCenterPage';
import { NAV_ITEMS } from '@/config/navigation';

export function App() {
  const placeholderItems = NAV_ITEMS.filter(
    (item) => !item.implemented
  );

  return (
    <BrowserRouter>
      <AuthProvider>
        <Routes>
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />
          <Route path="/select-business" element={<SelectBusinessPage />} />
          
          <Route element={<ProtectedRoute />}>
            <Route element={<DashboardLayout />}>
              <Route index element={<OverviewPage />} />
              <Route path="/settings" element={<SettingsPage />} />
              <Route path="/product-studio" element={<ProductStudioPage />} />
              <Route path="/market-research" element={<MarketResearchPage />} />
              <Route path="/profit-calculator" element={<ProfitCalculatorPage />} />
              <Route path="/analytics" element={<BusinessAnalyticsPage />} />
              <Route path="/marketing-studio" element={<MarketingStudioPage />} />
              <Route path="/campaigns" element={<CampaignManagerPage />} />
              <Route path="/engagement" element={<CustomerEngagementPage />} />
              <Route path="/growth-planner" element={<GrowthPlannerPage />} />
              <Route path="/agent-center" element={<AgentCenterPage />} />
              
              {placeholderItems.map((item) => (
                <Route
                  key={item.id}
                  path={item.path}
                  element={<PlaceholderPage item={item} />}
                />
              ))}
              <Route path="*" element={<Navigate to="/" replace />} />
            </Route>
          </Route>
        </Routes>
      </AuthProvider>
    </BrowserRouter>
  );
}

export default App;
