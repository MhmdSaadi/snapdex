import { backendRequest } from "@/services/backend"
import type { AISettings, Overview } from "@/features/library/types"

export function getOverview(): Promise<Overview> {
  return backendRequest<Overview>("/api/overview")
}

export function getAISettings(): Promise<AISettings> {
  return backendRequest<AISettings>("/api/settings/ai")
}
