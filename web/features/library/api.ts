import { backendRequest } from "@/services/backend"
import type { Overview } from "@/features/library/types"

export function getOverview(): Promise<Overview> {
  return backendRequest<Overview>("/api/overview")
}
