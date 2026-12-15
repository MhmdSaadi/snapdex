"use server"

import { revalidatePath } from "next/cache"

import { BackendError, backendRequest } from "@/services/backend"
import type {
  ActionState,
  SummaryActionResult,
  SummaryLevel,
} from "@/features/library/types"

export async function scanNowAction(): Promise<ActionState> {
  try {
    const result = await backendRequest<{ scanning: boolean }>("/api/scan", {
      method: "POST",
    })
    revalidatePath("/")
    return { ok: true, scanning: result.scanning }
  } catch {
    return {
      ok: false,
      message: "Couldn't start the scan. Check that the service is running.",
    }
  }
}

export async function generateSummaryAction(
  topicId: number,
  level: Exclude<SummaryLevel, "short">
): Promise<SummaryActionResult> {
  if (
    !Number.isInteger(topicId) ||
    topicId < 1 ||
    (level !== "medium" && level !== "normal")
  ) {
    return { ok: false, message: "Invalid summary request." }
  }

  try {
    const result = await backendRequest<{
      level: string
      summary: string
      cached: boolean
    }>(`/api/topics/${topicId}/summary`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ level }),
    })
    return { ok: true, summary: result.summary, cached: result.cached }
  } catch (error) {
    const message =
      error instanceof BackendError && error.status === 409
        ? "This topic is being updated. Try again after the scan finishes."
        : "Couldn't prepare the summary. Please try again."
    return { ok: false, message }
  }
}

export async function saveScheduleAction(hours: number): Promise<ActionState> {
  if (!Number.isFinite(hours) || hours < 1 || hours > 168) {
    return {
      ok: false,
      message: "Enter a scan interval between 1 and 168 hours.",
    }
  }

  try {
    await backendRequest<{ hours: number }>("/api/settings", {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ hours }),
    })
    revalidatePath("/")
    return { ok: true, message: "Scan schedule updated." }
  } catch {
    return {
      ok: false,
      message: "Couldn't save the schedule. Please try again.",
    }
  }
}
