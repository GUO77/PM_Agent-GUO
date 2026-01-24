export interface IceScore {
  impact: number;
  confidence: number;
  ease: number;
  score?: number; // 计算后的总分
}

export interface RiceScore {
  reach: number;
  impact: number;
  confidence: number;
  effort: number;
  score?: number; // 计算后的总分
}

export interface PainPoint {
  id: string;
  pain_point: string;
  root_cause: string;
  scenario: string;
  priority: "P0" | "P1" | "P2";
  ice_score?: IceScore | { impact: number; confidence: number; ease: number };
  ice_score_structured?: IceScore;
  rice_score?: RiceScore | { reach: number; impact: number; confidence: number; effort: number };
  rice_score_structured?: RiceScore;
  rice_score_versions?: Array<{
    version_id: string;
    rice_score: RiceScore;
    created_at: string;
    note?: string;
  }>;
  // 🔴 新增字段：用于层级视图和拖拽排序
  display_order?: number; // 用户拖拽排序后的顺序
  checked?: boolean; // 是否勾选（用于批量下载筛选），默认true
}

export interface BackgroundSection {
  problem: string;
  impact: string;
  data: string;
  data_source: string;
}

export interface UserStory {
  id: number;
  story: string;
  priority: "P0" | "P1" | "P2";
  related_pain_point_id?: string;
}

export interface FunctionalRequirement {
  id: string;
  name: string;
  description: string;
  acceptance_criteria: string[]; // 多条件列表
  priority: "P0" | "P1" | "P2";
  type?: "功能性" | "非功能性";  // 新增type字段
  related_user_story_id?: number;
  related_pain_point_id?: string;
  dependencies?: string[];
  // 🔴 新增字段：用于层级视图和勾选联动
  checked?: boolean; // 是否勾选（默认跟随父级痛点），用于批量下载筛选
  score?: number; // ICE/RICE评分（用于排序）
}

export interface AcceptanceCriterion {
  criterion: string;
  priority: "P0" | "P1" | "P2";
  is_global: boolean; // true为总体验收标准，false为功能级
}

export interface PRDDocument {
  title: string;
  background: string; // 向后兼容
  background_structured?: BackgroundSection;
  user_stories: string[]; // 向后兼容
  user_stories_structured?: UserStory[];
  functional_requirements: FunctionalRequirement[];
  acceptance_criteria: string[]; // 向后兼容
  acceptance_criteria_structured?: AcceptanceCriterion[];
  data_metrics?: string[];
}

export interface AnalysisResult {
  status: "success" | "error";
  analysis_summary: PainPoint[];
  generated_prd: PRDDocument;
}

export const mockAnalysisResult: AnalysisResult = {
  status: "success",
  analysis_summary: [
    {
      id: "pp-1",
      pain_point: "Sharing process is too slow",
      root_cause: "Image generation performance bottleneck",
      scenario: "User just finished a run, high dopamine, wants instant social validation.",
      priority: "P0",
    },
    {
      id: "pp-2",
      pain_point: "Data sync latency",
      root_cause: "Optimistic locking conflict",
      scenario: "User edits diet on mobile while desktop is open.",
      priority: "P1",
    },
    {
      id: "pp-3",
      pain_point: "Confusing onboarding flow",
      root_cause: "Too many steps before first value",
      scenario: "New users abandon during signup when asked for payment upfront.",
      priority: "P1",
    },
    {
      id: "pp-4",
      pain_point: "Missing offline support",
      root_cause: "No local data persistence layer",
      scenario: "User loses network in subway, app shows error instead of cached data.",
      priority: "P2",
    },
  ],
  generated_prd: {
    title: "Sharing Flow Optimization",
    background:
      "Current sharing generation takes >5s causing 30% drop-off. Users completing workouts have a 15-second window of peak motivation to share achievements. Our analytics show that users who share within this window have 3x higher retention rates. The current 5+ second generation time causes friction at this critical moment.",
    user_stories: [
      "As a runner, I want an instant report to share on social media immediately after completing my run.",
      "As a fitness enthusiast, I want to customize my share card with my personal achievements highlighted.",
      "As a social user, I want to preview my share before posting to ensure it looks good.",
      "As a returning user, I want my sharing preferences remembered for faster future shares.",
    ],
    functional_requirements: [
      {
        id: "REQ-01",
        name: "Async Pre-loading",
        description: "Pre-generate share image when run/workout stops, before user opens share dialog.",
      },
      {
        id: "REQ-02",
        name: "Progressive Rendering",
        description: "Show low-res preview instantly, then swap with high-res when ready.",
      },
      {
        id: "REQ-03",
        name: "Template Caching",
        description: "Cache user's preferred templates and recent achievements for instant personalization.",
      },
      {
        id: "REQ-04",
        name: "Offline Queue",
        description: "Queue shares when offline and auto-post when connection restored.",
      },
    ],
    acceptance_criteria: [
      "Image generation time < 1s for 95th percentile users",
      "Success rate > 99% for share generation",
      "Share completion rate increases by 20%",
      "User satisfaction score for sharing flow > 4.5/5",
    ],
  },
};

export const thinkingSteps = [
  { id: 1, emoji: "🔍", text: "Parsing feedback data...", delay: 0 },
  { id: 2, emoji: "🧠", text: "Extracting entities and themes...", delay: 800 },
  { id: 3, emoji: "📊", text: "Calculating RICE scores...", delay: 1600 },
  { id: 4, emoji: "🔗", text: "Mapping pain points to root causes...", delay: 2400 },
  { id: 5, emoji: "📝", text: "Generating PRD document...", delay: 3200 },
  { id: 6, emoji: "✅", text: "Analysis complete!", delay: 4000 },
];
