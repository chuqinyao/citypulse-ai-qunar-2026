export type Probabilities = { '7': number; '14': number; '30': number }

export type CitySummary = {
  rank: number
  city_id: string
  city_name: string
  province: string
  tagline: string
  citypulse_index: number
  confidence: number
  probabilities: Probabilities
  trend: string
  risk_level: '低' | '中' | '高'
  is_synthetic: boolean
}

export type Explanation = {
  feature: string
  label: string
  score: number
  contribution: number
  reason: string
}

export type CityDetail = CitySummary & {
  dimensions: Record<string, number>
  explanations: Explanation[]
  action_plan: {
    level: string
    window: string
    actions: string[]
    avoid: string
    risks: string[]
  }
  history: Array<{ date: string; attention: number; intent: number; event: number }>
  anomaly_score: number
  risk_penalty: number
  data_as_of: string
}

export type Backtest = {
  mode: string
  is_synthetic: boolean
  disclaimer: string
  protocol: string
  metrics: Record<string, number>
  cases: Array<{ city: string; cutoff: string; event_start: string; lead_days: number; rank: number; probability: number }>
}

