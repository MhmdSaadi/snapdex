export type Shot = {
  hash: string
  title: string
  purpose: string
  benefit: string
}

export type Topic = {
  id: number
  category: string
  topic: string
  summary: string | null
  summaryShort: string | null
  summaryMedium: string | null
  benefits: string[]
  items: string[]
  shots: Shot[]
  imagesDeleted: boolean
}

export type Category = {
  name: string
  count: number
}

export type Overview = {
  topics: Topic[]
  categories: Category[]
  stats: {
    topics: number
    shots: number
    categories: number
  }
  hours: number
  lastRun: string | null
  scanning: boolean
  errors: string[]
}

export type ActionState = {
  ok: boolean
  message?: string
  scanning?: boolean
}

export type SummaryLevel = "short" | "medium" | "normal"

export type AIProvider = "ollama" | "deepseek"

export type AISettings = {
  provider: AIProvider
  ollamaBaseUrl: string
  ollamaModel: string
  deepseekBaseUrl: string
  deepseekModel: string
  hasDeepseekApiKey: boolean
}

export type AISettingsInput = {
  provider: AIProvider
  ollamaBaseUrl: string
  ollamaModel: string
  deepseekBaseUrl: string
  deepseekModel: string
  deepseekApiKey?: string
  clearDeepseekApiKey?: boolean
}

export type SummaryActionResult =
  | {
      ok: true
      summary: string
      cached: boolean
      deletedImages: number
      imagesDeleted: boolean
    }
  | { ok: false; message: string }
