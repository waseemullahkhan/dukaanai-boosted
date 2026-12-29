import {
  LayoutDashboard,
  Compass,
  Sparkles,
  Globe,
  Megaphone,
  Target,
  Users,
  BarChart3,
  Calculator,
  Bot,
  Settings,
  type LucideIcon,
} from 'lucide-react';

export interface NavItemConfig {
  id: string;
  label: string;
  path: string;
  icon: LucideIcon;
  section: 'core' | 'growth' | 'operations' | 'system';
  phaseTag?: string;
  implemented: boolean;
  description: string;
  plannedCapabilities?: string[];
  targetPhase?: string;
}

export const NAV_ITEMS: NavItemConfig[] = [
  {
    id: 'overview',
    label: 'Overview',
    path: '/',
    icon: LayoutDashboard,
    section: 'core',
    implemented: true,
    description: 'Executive snapshot of sample store KPIs, trends, and activity.',
  },
  {
    id: 'growth-planner',
    label: 'AI Growth Planner',
    path: '/growth-planner',
    icon: Compass,
    section: 'growth',
    implemented: true,
    description: 'Structured growth roadmaps tailored to merchant revenue goals and seasonality.',
    plannedCapabilities: [
      'Quarterly & monthly goal breakdown tied to margin targets',
      'Prioritized growth playbooks based on store readiness',
      'Milestone tracking and weekly execution checklists',
      'Readiness checks before launching promotional sprints',
    ],
  },
  {
    id: 'product-studio',
    label: 'Product AI Studio',
    path: '/product-studio',
    icon: Sparkles,
    section: 'growth',
    implemented: true,
    description: 'Product catalog auditing, positioning analysis, and listing optimization.',
  },
  {
    id: 'market-research',
    label: 'Market Research',
    path: '/market-research',
    icon: Globe,
    section: 'growth',
    phaseTag: 'Phase 5',
    implemented: true,
    description: 'Category demand signals, pricing benchmarks, and competitive positioning.',
    plannedCapabilities: [
      'Category demand and seasonal trend summaries',
      'Price-band benchmarking against similar storefronts',
      'Customer review theme discovery',
      'Opportunity scoring for potential new SKUs',
    ],
  },
  {
    id: 'marketing-studio',
    label: 'Marketing Studio',
    path: '/marketing-studio',
    icon: Megaphone,
    section: 'growth',
    implemented: true,
    description: 'Multi-channel creative briefs, social copy, email sequences, and ad concepts.',
    plannedCapabilities: [
      'Channel-specific copy templates (social, email, search)',
      'Brand voice profile management',
      'Launch calendar and content pillar planning',
      'Offer framing tied to profit margin guardrails',
    ],
  },
  {
    id: 'campaign-manager',
    label: 'Campaign Manager',
    path: '/campaigns',
    icon: Target,
    section: 'operations',
    implemented: true,
    description: 'Central workspace to plan, budget, schedule, and review marketing campaigns.',
    plannedCapabilities: [
      'Campaign lifecycle tracker (Draft, Scheduled, Active, Completed)',
      'Budget allocation vs. break-even ROAS targets',
      'UTM link tagging and channel attribution placeholders',
      'Post-campaign retrospective summaries',
    ],
  },
  {
    id: 'customer-engagement',
    label: 'Customer Engagement',
    path: '/engagement',
    icon: Users,
    section: 'operations',
    implemented: true,
    description: 'Audience segmentation, retention flows, and repeat-purchase playbooks.',
    plannedCapabilities: [
      'RFM-style customer segment builder (VIP, At-Risk, New)',
      'Post-purchase follow-up and win-back flow blueprints',
      'FAQ and customer messaging library',
      'Loyalty and referral incentive modeling',
    ],
  },
  {
    id: 'business-analytics',
    label: 'Business Analytics',
    path: '/analytics',
    icon: BarChart3,
    section: 'operations',
    implemented: true,
    description: 'Deeper cohort, margin, SKU velocity, and channel performance visualizations.',
  },
  {
    id: 'profit-calculator',
    label: 'Profit Calculator',
    path: '/profit-calculator',
    icon: Calculator,
    section: 'operations',
    implemented: true,
    description: 'Unit economics calculator covering COGS, shipping, fees, discounts, and ad spend.',
  },
  {
    id: 'agent-center',
    label: 'Agent Center',
    path: '/agent-center',
    icon: Bot,
    section: 'system',
    phaseTag: 'Phase 4',
    implemented: true,
    description: 'Dedicated hub for AI growth specialists.',
    plannedCapabilities: [
      'Role-based specialist workspace (Strategy, Product, Marketing, Finance)',
      'Approval gates and transparent action logs',
      'Usage quotas, safety rules, and audit trails',
      'Explicit human-in-the-loop review before execution',
    ],
  },
  {
    id: 'settings',
    label: 'Settings',
    path: '/settings',
    icon: Settings,
    section: 'system',
    implemented: true,
    description: 'Business profile preview, theme preferences, and backend environment status.',
  },
];

export const NAV_SECTIONS: { id: NavItemConfig['section']; label: string }[] = [
  { id: 'core', label: 'Workspace' },
  { id: 'growth', label: 'Growth & Intelligence' },
  { id: 'operations', label: 'Operations & Analytics' },
  { id: 'system', label: 'Platform' },
];
